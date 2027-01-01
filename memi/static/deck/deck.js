/* The home card's hand of memi cards, dealt on the world map and shuffled
   every few seconds: a sample of what the game asks, drawn like a shared card
   (the "m" badge, the question on a round seal).

   <div class="memi-deck" data-base="/static/deck/" data-map="/static/map-world.png"
        data-color="#0d9488" data-font="/static/fonts/bricolage-card.woff2"></div>

   Every picture is public domain or CC0, so none asks for a credit. The same
   file is on memi.games (deck/), for the world edition's card there. */
(function () {
    var POOL = [
        // k: the file, c: the category (a hand holds one of each), w: a woman.
        { k: 'frida', c: 'people', w: 1 }, { k: 'curie', c: 'people', w: 1 },
        { k: 'earhart', c: 'people', w: 1 }, { k: 'einstein', c: 'people' },
        { k: 'pearl', c: 'art', w: 1 }, { k: 'monalisa', c: 'art', w: 1 },
        { k: 'starry', c: 'art' }, { k: 'wave', c: 'art' },
        { k: 'eiffel', c: 'monuments' }, { k: 'sphinx', c: 'monuments' },
        { k: 'liberty', c: 'monuments' },
        { k: 'redpanda', c: 'animals' }, { k: 'snowleopard', c: 'animals' },
        { k: 'saturn', c: 'space' }, { k: 'earth', c: 'space' },
        { k: 'moon', c: 'events' }, { k: 'moraine', c: 'landscapes' },
    ];
    // Where each of the five cards lies, in hundredths of the stage's width,
    // and its turn: a fan, as on the link preview.
    var SPOTS = [[7.9, 8.75, -12], [25, 6.25, -5], [42.1, 5, 2], [59.2, 6.25, 7], [76.3, 8.75, 13]];
    var EVERY = 4500;

    var CSS =
        '.memi-deck{position:relative;width:100%;aspect-ratio:1200/540;container-type:inline-size;margin:0 auto}' +
        '.memi-deck::before{content:"";position:absolute;inset:0;background:var(--deck-map);opacity:.35;' +
        '-webkit-mask:var(--deck-mask) center/100% auto no-repeat;mask:var(--deck-mask) center/100% auto no-repeat}' +
        '.memi-deck .dc{position:absolute;width:19.17cqw;height:25cqw;left:var(--x);top:var(--y);transform:rotate(var(--a));' +
        'background:#fff;border-radius:1.5cqw;padding:1cqw;box-shadow:0 .7cqw 2.3cqw rgb(0 0 0/.3);' +
        'transition:left .6s cubic-bezier(.3,1.3,.5,1),top .6s cubic-bezier(.3,1.3,.5,1),transform .6s cubic-bezier(.3,1.3,.5,1)}' +
        // Reset: the game's own card pictures are contained, not cut to fill.
        '.memi-deck .dc img{width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;' +
        'box-shadow:none;object-fit:cover;border-radius:1cqw;display:block;background:#f4f3f1}' +
        '.memi-deck .dm{position:absolute;left:1.83cqw;top:1.83cqw;width:3.33cqw;height:3.33cqw;border-radius:.83cqw;' +
        'background:#222;color:#fff;font:700 2.4cqw/3.2cqw "memi card",system-ui,sans-serif;text-align:center}' +
        '.memi-deck .ds{position:absolute;left:calc(78% - 4.33cqw);top:-4.33cqw;width:8.67cqw;height:8.67cqw;border-radius:50%;' +
        'background:#fff;box-shadow:0 1cqw 2.5cqw rgb(0 0 0/.16);display:grid;place-items:center}' +
        '.memi-deck .ds::before{content:"";position:absolute;inset:1.17cqw;border:.17cqw solid #222;border-radius:50%}' +
        '.memi-deck .ds span{font:700 2.5cqw/.9 "memi card",system-ui,sans-serif;color:#151515;text-align:center;' +
        'letter-spacing:-.1cqw;transform:rotate(6deg)}' +
        '.memi-deck.gather .dc{left:40.4cqw!important;top:6cqw!important;transform:rotate(0)}' +
        '@media(prefers-reduced-motion:reduce){.memi-deck .dc{transition:none}}';

    var fontLoaded = false;

    function shuffled(list) {
        var a = list.slice();
        for (var i = a.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1)), t = a[i];
            a[i] = a[j]; a[j] = t;
        }
        return a;
    }

    // Five cards from five categories, always a woman among them, and the
    // red panda more often than not.
    function hand() {
        var women = POOL.filter(function (p) { return p.w; });
        var out = [women[Math.floor(Math.random() * women.length)]];
        var panda = POOL.filter(function (p) { return p.k === 'redpanda'; })[0];
        if (Math.random() < 0.6 && out[0].c !== panda.c) out.push(panda);
        shuffled(POOL).forEach(function (p) {
            if (out.length < 5 && !out.some(function (o) { return o.c === p.c; })) out.push(p);
        });
        return shuffled(out);
    }

    function deck(stage) {
        if (stage.dataset.dealt) return;
        stage.dataset.dealt = '1';
        var base = stage.dataset.base || '/static/deck/';
        stage.style.setProperty('--deck-map', stage.dataset.color || '#0d9488');
        stage.style.setProperty('--deck-mask', 'url("' + (stage.dataset.map || '/static/map-world.png') + '")');
        stage.setAttribute('aria-hidden', 'true');
        if (!fontLoaded && typeof FontFace !== 'undefined') {
            fontLoaded = true;
            new FontFace('memi card', 'url(' + (stage.dataset.font || '/static/fonts/bricolage-card.woff2') + ')')
                .load().then(function (f) { document.fonts.add(f); }, function () {});
        }
        var cards = SPOTS.map(function (s) {
            var el = document.createElement('div');
            el.className = 'dc';
            el.style.cssText = '--x:' + s[0] + 'cqw;--y:' + s[1] + 'cqw;--a:' + s[2] + 'deg';
            el.innerHTML = '<img alt=""><div class="dm">m</div><div class="ds"><span></span></div>';
            stage.appendChild(el);
            return el;
        });
        var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
        var next = hand();

        function show(h) {
            cards.forEach(function (el, i) {
                el.querySelector('img').src = base + h[i].k + '.jpg';
                el.querySelector('span').innerHTML = h[i].c === 'people' ? 'who<br>is it?' : 'what<br>is it?';
            });
        }
        function preload(h) {
            h.forEach(function (p) { new Image().src = base + p.k + '.jpg'; });
        }
        function shuffle() {
            if (!stage.isConnected) return; // the game has started
            if (!document.hidden) {
                var h = next;
                next = hand();
                stage.classList.add('gather');
                setTimeout(function () {
                    show(h);
                    stage.classList.remove('gather');
                    preload(next);
                }, 650);
            }
            setTimeout(shuffle, EVERY);
        }
        show(next);
        next = hand();
        // Without motion, one hand and no shuffling.
        if (!still) {
            setTimeout(function () { preload(next); }, 1500);
            setTimeout(shuffle, EVERY);
        }
    }

    function init() {
        if (!document.getElementById('memi-deck-css')) {
            var style = document.createElement('style');
            style.id = 'memi-deck-css';
            style.textContent = CSS;
            document.head.appendChild(style);
        }
        Array.prototype.forEach.call(document.querySelectorAll('.memi-deck'), deck);
    }

    window.memiDeck = init;
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
