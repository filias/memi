/* The home card's hand of memi cards, dealt on the world map and shuffled
   every few seconds: a sample of what the game asks, drawn like a shared card
   (the "m" badge, the question on a round seal). A card opens its category
   with that very card first: its shared-card address, /<category>/c/<code>.

   <div class="memi-deck" data-base="/static/deck/" data-map="/static/map-world.png"
        data-color="#0d9488" data-font="/static/fonts/bricolage-card.woff2"
        data-site="" data-fill="#card"></div>

   data-site: where the links go ("" on world itself). data-fill: the element
   whose height the hand may grow into (world's game card); without it the
   hand keeps a wide, low fan.

   Every picture is public domain or CC0, so none asks for a credit. Each is
   cut so its subject sits where a card shows it: clear of the badge (top
   left), the seal (top) and the right third, which the next card covers. The same
   file is on memi.games (deck/), for the world edition's card there. */
(function () {
    var POOL = [
        // k: the file, c: the kind (a hand holds one of each), w: a woman,
        // u: the card in world (seo.card_code of its category key and item).
        { k: 'parks', c: 'people', w: 1, u: '/people/c/1362f125' },
        { k: 'gandhi', c: 'people', u: '/people/c/1fcd5d36' },
        { k: 'frida', c: 'people', w: 1, u: '/people/c/378723b5' },
        { k: 'curie', c: 'people', w: 1, u: '/people/c/82bd3c24' },
        { k: 'earhart', c: 'people', w: 1, u: '/people/c/9e9075ae' },
        { k: 'einstein', c: 'people', u: '/people/c/912901ae' },
        { k: 'pearl', c: 'art', w: 1, u: '/paintings/c/0d084548' },
        { k: 'monalisa', c: 'art', w: 1, u: '/paintings/c/c6fd2be5' },
        { k: 'starry', c: 'art', u: '/paintings/c/ac6ff901' },
        { k: 'wave', c: 'art', u: '/paintings/c/b2e99440' },
        { k: 'eiffel', c: 'monuments', u: '/monuments/c/8a1304eb' },
        { k: 'sphinx', c: 'monuments', u: '/monuments/c/bb696f60' },
        { k: 'liberty', c: 'monuments', u: '/monuments/c/11a5e264' },
        { k: 'redpanda', c: 'animals', u: '/animals/c/32d6dedc' },
        { k: 'snowleopard', c: 'animals', u: '/animals/c/e5838b00' },
        { k: 'saturn', c: 'space', u: '/solar-system/c/75dd4e92' },
        { k: 'earth', c: 'space', u: '/solar-system/c/2626ca62' },
        { k: 'moon', c: 'events', u: '/events/c/65b685d6' },
        { k: 'moraine', c: 'landscapes', u: '/landscapes/c/2f1ea6b3' },
    ];
    // Each card's turn, and how far it sits below the middle one (in card
    // heights): a fan, as on the link preview.
    var TURN = [-12, -5, 2, 7, 13];
    var DROP = [0.15, 0.05, 0, 0.05, 0.15];
    var EVERY = 4500;
    var MAP_RATIO = 497 / 1200; // the map's height to its width
    // A new hand: the cards stay where they lie, and each fades to its new
    // picture, left to right.
    var FADE = 350, STAGGER = 140;

    // Sizes in --cw, the card's width, so the whole card scales as one.
    var CSS =
        // Above the game card's answer overlay, which is see-through but would take the clicks.
        '.memi-deck{position:relative;z-index:1;width:100%;margin:0 auto}' +
        '.memi-deck::before{content:"";position:absolute;inset:0;background:var(--deck-map);opacity:.35;' +
        '-webkit-mask:var(--deck-mask) center/100% auto no-repeat;mask:var(--deck-mask) center/100% auto no-repeat}' +
        // Split (data-fill): the map's top half at the top of the space, its
        // bottom half at the bottom, and the hand between them.
        '.memi-deck.split::before,.memi-deck.split::after{content:"";position:absolute;left:0;right:0;height:var(--half);' +
        'background:var(--deck-map);opacity:.35}' +
        '.memi-deck.split::before{inset:0 0 auto;-webkit-mask:var(--deck-mask) top/100% auto no-repeat;' +
        'mask:var(--deck-mask) top/100% auto no-repeat}' +
        '.memi-deck.split::after{inset:auto 0 0;-webkit-mask:var(--deck-mask) bottom/100% auto no-repeat;' +
        'mask:var(--deck-mask) bottom/100% auto no-repeat}' +
        '.memi-deck .dc{position:absolute;z-index:1;width:var(--cw);height:calc(var(--cw)*1.3);left:var(--x);top:var(--y);' +
        'transform:rotate(var(--a));background:#fff;border-radius:calc(var(--cw)*.078);padding:calc(var(--cw)*.052);' +
        'box-shadow:0 calc(var(--cw)*.035) calc(var(--cw)*.12) rgb(0 0 0/.3);cursor:pointer}' +
        // Reset: the game's own card pictures are contained, not cut to fill.
        '.memi-deck .dc img{width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;' +
        'box-shadow:none;object-fit:cover;border-radius:calc(var(--cw)*.052);display:block;background:#f4f3f1;' +
        'transition:opacity ' + FADE + 'ms}' +
        '.memi-deck .dm{position:absolute;left:calc(var(--cw)*.095);top:calc(var(--cw)*.095);width:calc(var(--cw)*.174);' +
        'height:calc(var(--cw)*.174);border-radius:calc(var(--cw)*.043);background:#222;color:#fff;' +
        'font:700 calc(var(--cw)*.125)/calc(var(--cw)*.167) "memi card",system-ui,sans-serif;text-align:center}' +
        '.memi-deck .ds{position:absolute;z-index:2;left:var(--sx);top:var(--sy);pointer-events:none;' +
        'width:calc(var(--cw)*.452);height:calc(var(--cw)*.452);border-radius:50%;background:#fff;' +
        'box-shadow:0 calc(var(--cw)*.05) calc(var(--cw)*.13) rgb(0 0 0/.16);display:grid;place-items:center}' +
        '.memi-deck .ds::before{content:"";position:absolute;inset:calc(var(--cw)*.061);' +
        'border:max(1px,calc(var(--cw)*.009)) solid #222;border-radius:50%}' +
        '.memi-deck .ds span{font:700 calc(var(--cw)*.13)/.9 "memi card",system-ui,sans-serif;color:#151515;' +
        'text-align:center;letter-spacing:calc(var(--cw)*-.005);transform:rotate(var(--a));transition:opacity ' + FADE + 'ms}' +
        '.memi-deck .out{opacity:0}';

    var fontLoaded = false;

    function shuffled(list) {
        var a = list.slice();
        for (var i = a.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1)), t = a[i];
            a[i] = a[j]; a[j] = t;
        }
        return a;
    }

    // Five cards of five kinds, always a woman among them, the red panda
    // more often than not, and none of the hand on the table (``last``).
    function hand(last) {
        var pool = POOL.filter(function (p) { return last.indexOf(p) < 0; });
        var women = pool.filter(function (p) { return p.w; });
        var out = [women[Math.floor(Math.random() * women.length)]];
        var panda = pool.filter(function (p) { return p.k === 'redpanda'; })[0];
        if (panda && Math.random() < 0.6) out.push(panda);
        shuffled(pool).forEach(function (p) {
            if (out.length < 5 && !out.some(function (o) { return o.c === p.c; })) out.push(p);
        });
        return shuffled(out);
    }

    function deck(stage) {
        if (stage.dataset.dealt) return;
        stage.dataset.dealt = '1';
        var base = stage.dataset.base || '/static/deck/';
        var site = stage.dataset.site || '';
        stage.style.setProperty('--deck-map', stage.dataset.color || '#0d9488');
        stage.style.setProperty('--deck-mask', 'url("' + (stage.dataset.map || '/static/map-world.png') + '")');
        // The category menus are the way in for a screen reader; these are a picture.
        stage.setAttribute('aria-hidden', 'true');
        if (!fontLoaded && typeof FontFace !== 'undefined') {
            fontLoaded = true;
            new FontFace('memi card', 'url(' + (stage.dataset.font || '/static/fonts/bricolage-card.woff2') + ')')
                .load().then(function (f) { document.fonts.add(f); }, function () {});
        }
        var table = [];
        var cards = TURN.map(function (turn, i) {
            var el = document.createElement('div');
            el.className = 'dc';
            el.style.setProperty('--a', turn + 'deg');
            el.innerHTML = '<img alt=""><div class="dm">m</div>';
            el.addEventListener('click', function (e) {
                // On memi.games the hand sits in a link to world: this card, not the home page.
                e.preventDefault();
                e.stopPropagation();
                if (table[i]) window.location.href = site + table[i].u;
            });
            stage.appendChild(el);
            return el;
        });
        // The seals lie over every card, so a card never hides its
        // neighbour's question.
        var seals = TURN.map(function (turn) {
            var el = document.createElement('div');
            el.className = 'ds';
            el.style.setProperty('--a', (turn + 6) + 'deg');
            el.innerHTML = '<span></span>';
            stage.appendChild(el);
            return el;
        });

        // The hand as big as the space allows: as wide as the stage, each
        // card showing at least two thirds of itself, and as tall as the card
        // it sits in leaves room for (data-fill).
        function layout() {
            var w = stage.clientWidth;
            if (!w) return;
            var fill = stage.dataset.fill && document.querySelector(stage.dataset.fill);
            var room = fill ? fill.clientHeight - 120 : w * 0.45;
            var cw = Math.max(Math.min(w / 3.96, room / 1.75), w * 0.17);
            var ch = cw * 1.3, top = cw * 0.38, edge = cw * 0.62;
            var step = (w - 2 * edge) / 4;
            var need = top + ch * 1.27;
            var height = fill ? Math.max(need, room) : Math.max(need, w * 0.36);
            stage.classList.toggle('split', !!fill);
            stage.style.setProperty('--half', w * MAP_RATIO / 2 + 'px');
            var drop = (height - top - ch * 1.27) / 2;
            var seal = cw * 0.452;
            stage.style.setProperty('--cw', cw + 'px');
            stage.style.height = height + 'px';
            cards.forEach(function (el, i) {
                var x = edge + i * step - cw / 2, y = top + drop + DROP[i] * ch;
                el.style.setProperty('--x', x + 'px');
                el.style.setProperty('--y', y + 'px');
                // The seal just above the card's top edge, a little right of
                // centre, where the card's turn takes that point: it covers
                // only the picture's top sliver.
                var r = TURN[i] * Math.PI / 180, dx = cw * 0.08, dy = -ch / 2 - cw * 0.08;
                var cx = x + cw / 2 + dx * Math.cos(r) - dy * Math.sin(r);
                var cy = y + ch / 2 + dx * Math.sin(r) + dy * Math.cos(r);
                seals[i].style.setProperty('--sx', cx - seal / 2 + 'px');
                seals[i].style.setProperty('--sy', cy - seal / 2 + 'px');
            });
        }
        layout();
        if (window.ResizeObserver) {
            var watch = new ResizeObserver(layout);
            watch.observe(stage);
        }

        var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
        function put(i, p) {
            table[i] = p;
            cards[i].querySelector('img').src = base + p.k + '.jpg';
            seals[i].firstChild.innerHTML = p.c === 'people' ? 'who<br>is it?' : 'what<br>is it?';
        }
        function show(h) {
            table = h.slice();
            h.forEach(function (p, i) { put(i, p); });
        }
        // One card to its new picture: out, the new one in once it has loaded.
        function change(i, p) {
            var img = cards[i].querySelector('img'), words = seals[i].firstChild;
            img.classList.add('out');
            words.classList.add('out');
            setTimeout(function () {
                put(i, p);
                var back = function () {
                    img.classList.remove('out');
                    words.classList.remove('out');
                };
                if (img.complete) back();
                else img.onload = img.onerror = back;
            }, FADE);
        }
        function preload(h) {
            h.forEach(function (p) { new Image().src = base + p.k + '.jpg'; });
        }
        show(hand([]));
        var next = hand(table);
        function shuffle() {
            if (!stage.isConnected) return; // the game has started
            if (!document.hidden) {
                var h = next;
                h.forEach(function (p, i) {
                    setTimeout(function () { change(i, p); }, i * STAGGER);
                });
                next = hand(h);
                setTimeout(function () { preload(next); }, FADE * 2 + 5 * STAGGER);
            }
            setTimeout(shuffle, EVERY);
        }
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
