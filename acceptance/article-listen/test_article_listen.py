"""article-listen capability acceptance test'leri (black-box).

Kullanıcılar ve makaleler her testte benzersiz üretilir; testler birbirinin verisine dayanmaz.

Test tarayıcısında gerçek ses yoktur. Tarayıcının standart `speechSynthesis` / `SpeechSynthesisUtterance`
arayüzü, sayfa açılmadan önce sahtesiyle değiştirilir: verilen ve okunmaya başlanan metinleri kaydeder, bir
metnin bitişini testin istediği ana bırakır ve gerçek tarayıcı gibi `cancel` sonrasında `error` olayı yollar.
"""
import re
import uuid

from playwright.sync_api import expect

PASSWORD = "jakejake"
LISTEN = "Dinle"
PAUSE = "Duraklat"
RESUME = "Sürdür"
STOP = "Durdur"
CONTROLS = (LISTEN, PAUSE, RESUME, STOP)
ERROR_TEXT = "Sesli okunamadı"
CANCEL_KEY = "test-speech-cancelled"
MAX_CHUNK = 200

_FAKE_SPEECH_JS = """
(() => {
    const given = [];
    const started = [];
    let queue = [];
    let current = null;
    let paused = false;
    let auto = false;
    let failing = false;
    let timer = null;

    const emit = (utterance, type, detail) => {
        const event = Object.assign(new Event(type), { utterance, charIndex: 0 }, detail);
        utterance.dispatchEvent(event);
        const handler = utterance['on' + type];
        if (handler) handler.call(utterance, event);
    };
    const schedule = () => {
        clearTimeout(timer);
        timer = setTimeout(finish, 5);
    };
    const pump = () => {
        if (current || paused || !queue.length) return;
        const utterance = queue.shift();
        if (failing) {
            emit(utterance, 'error', { error: 'synthesis-failed' });
            setTimeout(pump, 0);
            return;
        }
        current = utterance;
        started.push({ text: utterance.text, lang: utterance.lang });
        emit(utterance, 'start');
        if (auto) schedule();
    };
    const finish = () => {
        if (!current || paused) return;
        const utterance = current;
        current = null;
        emit(utterance, 'end');
        setTimeout(pump, 0);
    };

    class FakeUtterance extends EventTarget {
        constructor(text = '') {
            super();
            Object.assign(this, {
                text: String(text), lang: '', voice: null, volume: 1, rate: 1, pitch: 1,
                onstart: null, onend: null, onerror: null, onpause: null, onresume: null,
                onboundary: null, onmark: null,
            });
        }
    }

    class FakeSynthesis extends EventTarget {
        onvoiceschanged = null;
        get speaking() { return current !== null || queue.length > 0; }
        get pending() { return queue.length > 0; }
        get paused() { return paused; }
        getVoices() {
            return [{ lang: 'tr-TR', name: 'Test', voiceURI: 'test', default: true, localService: true }];
        }
        speak(utterance) {
            given.push(utterance.text);
            queue.push(utterance);
            setTimeout(pump, 0);
        }
        cancel() {
            const active = current;
            const waiting = queue;
            current = null;
            queue = [];
            clearTimeout(timer);
            if (!active && !waiting.length) return;
            sessionStorage.setItem('""" + CANCEL_KEY + """', '1');
            setTimeout(() => {
                if (active) emit(active, 'error', { error: 'interrupted' });
                waiting.forEach(item => emit(item, 'error', { error: 'canceled' }));
                pump();
            }, 0);
        }
        pause() {
            paused = true;
            clearTimeout(timer);
            if (current) emit(current, 'pause');
        }
        resume() {
            if (!paused) return;
            paused = false;
            if (!current) return pump();
            emit(current, 'resume');
            if (auto) schedule();
        }
    }

    Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: new FakeSynthesis() });
    Object.defineProperty(window, 'SpeechSynthesisUtterance', {
        configurable: true, writable: true, value: FakeUtterance,
    });
    window.__speech = {
        given,
        started,
        current: () => (current ? current.text : null),
        idle: () => current === null && queue.length === 0,
        quiet: () => paused || (current === null && queue.length === 0),
        finish,
        run: () => { auto = true; if (current) schedule(); },
        fail: () => { failing = true; },
    };
})();
"""

# `speechSynthesis` özelliği hiç olmayan tarayıcı.
_NO_SPEECH_JS = """
(() => {
    delete window.speechSynthesis;
    delete Window.prototype.speechSynthesis;
})();
"""


# API yardımcıları


def _unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def _register(api):
    """Yeni bir kullanıcı kaydeder -> token."""
    username = _unique("jake")
    user = {"username": username, "email": f"{username}@jake.jake", "password": PASSWORD}
    status, body = api.post("/api/users", {"user": user})
    assert status == 201, f"ön koşul: kayıt başarısız ({status}, {body})"
    return body["user"]["token"]


def _create_article(api, body, **overrides):
    fields = {"title": _unique("Makale"), "description": "Ever wonder how?", "body": body}
    fields.update(overrides)
    status, response = api.post("/api/articles", {"article": fields}, token=_register(api))
    assert status == 201, f"ön koşul: makale oluşturulamadı ({status}, {response})"
    return response["article"]


# Metin yardımcıları


def _words(text):
    return re.findall(r"[^\W_]+", text)


def _contains_run(words, run):
    return any(words[i:i + len(run)] == run for i in range(len(words) - len(run) + 1))


def _sentence(name):
    """200 karaktere sığan ama başka bir cümleyle birlikte sığmayan, sözcükleri benzersiz bir cümle."""
    words = [f"{name.capitalize()}00"]
    while len(" ".join(words)) < 175:
        words.append(f"{name}{len(words):02d}")
    return " ".join(words) + "."


SENTENCES = [_sentence(name) for name in ("elma", "armut", "kiraz", "incir")]
LISTEN_BODY = " ".join(SENTENCES)


# Tarayıcı yardımcıları


def _eventually(page, read, done):
    """Gecikmeli güncellemeler için: `done` sağlanana kadar en çok 5 sn okur."""
    value = read()
    for _ in range(50):
        if done(value):
            break
        page.wait_for_timeout(100)
        value = read()
    return value


def _button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def _controls(page, expected):
    """Görünen sesli okuma düğmeleri; `expected` olana kadar en çok 5 sn bekler."""
    return _eventually(
        page,
        lambda: [name for name in CONTROLS if _button(page, name).count() > 0],
        lambda names: names == expected,
    )


def _wait_for_article(page):
    """Gövde görünene ve sayfanın istekleri bitene kadar bekler."""
    expect(page.locator(".article-content")).to_be_visible()
    page.wait_for_load_state("networkidle")


def _open_article(page, api, body):
    """Sahte sesli okumayla, yayımlanmış bir makalenin sayfasını oturumsuz açar."""
    article = _create_article(api, body)
    page.add_init_script(_FAKE_SPEECH_JS)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    return article


def _started(page):
    """Okunmaya başlanan metinler, sırayla."""
    return page.evaluate("() => window.__speech.started.map(item => item.text)")


def _wait_started_after(page, count):
    page.wait_for_function("count => window.__speech.started.length > count", arg=count, timeout=5000)


def _listen(page):
    """`Dinle`ye basar ve ilk metnin okunmaya başlanmasını bekler."""
    count = len(_started(page))
    _button(page, LISTEN).click()
    _wait_started_after(page, count)


def _advance_to(page, sentence):
    """Okunan metinleri tek tek bitirerek `sentence` okunana kadar ilerler."""
    target = _words(sentence)
    for _ in range(20):
        page.wait_for_function("() => window.__speech.current() !== null", timeout=5000)
        if _words(page.evaluate("() => window.__speech.current()"))[:len(target)] == target:
            return
        page.evaluate("() => window.__speech.finish()")
    raise AssertionError(f"cümle okunmaya başlanmadı: {sentence[:30]} ({_started(page)})")


def _listen_to_end(page):
    """Okunan metinler art arda biter; tarayıcıya yeni metin gelmeyene kadar bekler."""
    page.evaluate("() => window.__speech.run()")
    previous, stable = -1, 0
    for _ in range(150):
        page.wait_for_timeout(200)
        count, idle = page.evaluate("() => [window.__speech.started.length, window.__speech.idle()]")
        stable = stable + 1 if idle and count == previous else 0
        previous = count
        if stable == 3:
            return
    raise AssertionError("okuma bitmedi")


def _falls_silent(page):
    """Okuma susuyor ve susmuş kalıyor mu."""
    quiet = "() => window.__speech.quiet()"
    if not _eventually(page, lambda: page.evaluate(quiet), bool):
        return False
    count = len(_started(page))
    page.wait_for_timeout(500)
    return page.evaluate(quiet) and len(_started(page)) == count


# Dinle düğmesi


def test_button_is_above_body_and_reading_does_not_autostart(page, api, record_property):
    record_property("wi", "AC-article-listen-001")
    _open_article(page, api, LISTEN_BODY)
    button = _button(page, LISTEN)
    expect(button).to_be_visible()
    box, body = button.bounding_box(), page.locator(".article-content").bounding_box()
    assert box["y"] + box["height"] <= body["y"] + 1  # AC-article-listen-001/1
    page.wait_for_timeout(1000)  # geç başlayan bir okuma da yakalansın
    given = page.evaluate("() => window.__speech.given")
    assert [text for text in given if text.strip()] == []  # AC-article-listen-001/2


def test_no_button_without_speech_synthesis(page, api, record_property):
    record_property("wi", "AC-article-listen-002")
    article = _create_article(api, LISTEN_BODY)
    page.add_init_script(_NO_SPEECH_JS)
    page.goto(f"/article/{article['slug']}")
    _wait_for_article(page)
    assert page.evaluate("() => 'speechSynthesis' in window") is False, "ön koşul: özellik kaldırılamadı"
    page.wait_for_timeout(500)  # geç eklenen bir düğme de yakalansın
    expect(_button(page, LISTEN)).to_have_count(0)  # AC-article-listen-002/1
    expect(page.locator(".article-content")).to_be_visible()  # AC-article-listen-002/2


def test_no_button_on_warning_gate(page, api, record_property):
    record_property("wi", "AC-article-listen-003")
    article = _create_article(api, LISTEN_BODY, contentWarning=_unique("uyari"))
    page.add_init_script(_FAKE_SPEECH_JS)
    page.goto(f"/article/{article['slug']}")
    expect(page.locator(".content-warning-gate")).to_be_visible()
    page.wait_for_load_state("networkidle")
    expect(_button(page, LISTEN)).to_have_count(0)  # AC-article-listen-003/1
    _button(page, "Yine de oku").click()
    expect(_button(page, LISTEN)).to_be_visible()  # AC-article-listen-003/2


# Okunan metin


def test_title_and_body_are_read_in_order(page, api, record_property):
    record_property("wi", "AC-article-listen-004")
    body = "\n\n".join(
        [
            "## Bölüm başlığı",
            "Bu bir paragraftır.",
            "- Birinci madde\n- İkinci madde",
            "| Şehir | Nüfus |\n| --- | --- |\n| Ankara | Kalabalık |",
        ]
    )
    article = _open_article(page, api, body)
    _listen(page)
    _listen_to_end(page)
    started = page.evaluate("() => window.__speech.started")
    assert _words(started[0]["text"]) == _words(article["title"])  # AC-article-listen-004/1
    expected = (
        "Bölüm başlığı Bu bir paragraftır Birinci madde İkinci madde Şehir Nüfus Ankara Kalabalık"
    )
    assert _words(" ".join(item["text"] for item in started[1:])) == _words(expected)  # AC-article-listen-004/2
    assert all(item["lang"].startswith("tr") for item in started), started  # AC-article-listen-004/3


def test_code_and_addresses_are_not_read(page, api, record_property):
    record_property("wi", "AC-article-listen-005")
    body = "\n\n".join(
        [
            "Kurulum için `satiricikod` komutunu çalıştırın.",
            "```\nblokkodu calistir\n```",
            "Ayrıntılar [rehber](https://adresornegi.example/belgeyolu) sayfasında yazılıdır.",
            "![resimaltmetni](https://adresornegi.example/gorsel.png)",
        ]
    )
    _open_article(page, api, body)
    # Ön koşul: gövdede `Kopyala` düğmesi vardır; yoksa "geçmez" satırı boş yere geçerdi.
    expect(page.locator(".article-content").get_by_role("button", name="Kopyala", exact=True)).to_be_visible()
    _listen(page)
    _listen_to_end(page)
    words = _words(" ".join(_started(page)))
    assert not {"satiricikod", "blokkodu", "calistir"} & set(words), words  # AC-article-listen-005/1
    unread = {"Kopyala", "resimaltmetni", "https", "adresornegi", "example", "belgeyolu", "gorsel", "png"}
    assert not unread & set(words), words  # AC-article-listen-005/2
    around = ["Kurulum için komutunu çalıştırın", "Ayrıntılar rehber sayfasında yazılıdır"]
    assert all(_contains_run(words, _words(run)) for run in around), words  # AC-article-listen-005/3


def test_long_article_is_read_to_the_end_in_short_pieces(page, api, record_property):
    record_property("wi", "AC-article-listen-006")
    first = " ".join(f"sozcuk{n:03d}" for n in range(60)) + "x"
    assert len(first) == 600, "ön koşul: ilk paragraf 600 karakter olmalı"
    others = [
        " ".join(f"Cümle{p:02d} parça{p:02d}a parça{p:02d}b parça{p:02d}c sonu{p:02d}." for _ in range(3))
        for p in range(36)
    ]
    body = "\n\n".join([first, *others])
    assert len(body) > 5000, "ön koşul: gövde 5000 karakterden uzun olmalı"
    _open_article(page, api, body)
    _listen(page)
    _listen_to_end(page)
    assert _words(" ".join(_started(page)[1:])) == _words(body)  # AC-article-listen-006/1
    given = page.evaluate("() => window.__speech.given")
    assert max(len(text) for text in given) <= MAX_CHUNK  # AC-article-listen-006/2
    assert _controls(page, [LISTEN]) == [LISTEN]  # AC-article-listen-006/3


# Duraklatma, sürdürme ve durdurma


def test_pause_silences_reading(page, api, record_property):
    record_property("wi", "AC-article-listen-007")
    _open_article(page, api, LISTEN_BODY)
    _listen(page)
    _button(page, PAUSE).click()
    assert _falls_silent(page)  # AC-article-listen-007/1
    assert _controls(page, [RESUME, STOP]) == [RESUME, STOP]  # AC-article-listen-007/2


def test_resume_continues_from_start_of_interrupted_sentence(page, api, record_property):
    record_property("wi", "AC-article-listen-008")
    article = _open_article(page, api, LISTEN_BODY)
    _listen(page)
    _advance_to(page, SENTENCES[2])
    _button(page, PAUSE).click()
    expect(_button(page, RESUME)).to_be_visible()
    count = len(_started(page))
    _button(page, RESUME).click()
    _wait_started_after(page, count)
    third = _words(SENTENCES[2])
    assert _words(_started(page)[count])[:len(third)] == third  # AC-article-listen-008/1
    assert _controls(page, [PAUSE, STOP]) == [PAUSE, STOP]  # AC-article-listen-008/3
    _listen_to_end(page)
    earlier = set(_words(" ".join([article["title"], *SENTENCES[:2]])))
    assert not earlier & set(_words(" ".join(_started(page)[count:])))  # AC-article-listen-008/2


def test_stop_then_listen_starts_from_title(page, api, record_property):
    record_property("wi", "AC-article-listen-009")
    article = _open_article(page, api, LISTEN_BODY)
    _listen(page)
    _advance_to(page, SENTENCES[1])
    _button(page, STOP).click()
    assert (_falls_silent(page), _controls(page, [LISTEN])) == (True, [LISTEN])  # AC-article-listen-009/1
    count = len(_started(page))
    _button(page, LISTEN).click()
    _wait_started_after(page, count)
    assert _words(_started(page)[count]) == _words(article["title"])  # AC-article-listen-009/2


# Sayfadan çıkınca susma


def test_in_app_navigation_cancels_reading(page, api, record_property):
    record_property("wi", "AC-article-listen-010")
    _open_article(page, api, LISTEN_BODY)
    _listen(page)
    page.locator(".navbar").get_by_role("link", name="Ana Sayfa", exact=True).click()
    expect(page.locator(".article-content")).to_have_count(0)
    idle = "() => window.__speech.idle()"
    cancelled = _eventually(page, lambda: page.evaluate(idle), bool)
    count = len(_started(page))
    for _ in range(5):
        page.evaluate("() => window.__speech.finish()")
        page.wait_for_timeout(100)
    assert cancelled and page.evaluate(idle) and len(_started(page)) == count  # AC-article-listen-010/1


def test_reload_cancels_reading(page, api, record_property):
    record_property("wi", "AC-article-listen-011")
    _open_article(page, api, LISTEN_BODY)
    _listen(page)
    page.wait_for_function("() => window.__speech.current() !== null", timeout=5000)
    # Yalnızca ayrılma sırasındaki iptal sayılsın.
    page.evaluate("key => sessionStorage.removeItem(key)", CANCEL_KEY)
    page.reload()
    _wait_for_article(page)
    assert page.evaluate("key => sessionStorage.getItem(key)", CANCEL_KEY) == "1"  # AC-article-listen-011/1
    assert _controls(page, [LISTEN]) == [LISTEN]  # AC-article-listen-011/2


# Okuma başarısız olursa


def test_speech_error_shows_message(page, api, record_property):
    record_property("wi", "AC-article-listen-012")
    _open_article(page, api, LISTEN_BODY)
    page.evaluate("() => window.__speech.fail()")
    _button(page, LISTEN).click()
    expect(page.get_by_text(ERROR_TEXT, exact=True)).to_be_visible()  # AC-article-listen-012/1
    expect(_button(page, LISTEN)).to_be_visible()  # AC-article-listen-012/2
