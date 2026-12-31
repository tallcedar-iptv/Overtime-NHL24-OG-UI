"""The Prime circle, from the movie's own instructions (suite_scorehold.steady and place).

In the game the power play label and time are too high for the first moments after a penalty is called and right by the
puck drop camera. So the movie as written now never hides or squeezes that face just before it is needed and makes no new
text then. The opening badge's lines stay below the logo. A small stand-in runs the face's instructions here; the game's
own player is not in it, so none of this is proven in the game."""
import pathlib
import struct

import pytest

from overtime_roster.app import suite_scorebug as sb
from overtime_roster.app import suite_scorehold as hold

CAP = 0.7                                # height of a capital, of the text size
RING = 7                                 # the power play ring is this far inside the puck
NAMED = (0x04, 0x46, 0x4f, 0x5d, 0x5e, 0x60, 0x61, 0x66, 0x68)


def _abc(movie):
    seen = []
    real, hold._change = hold._change, lambda abc: seen.append(abc)
    try:
        hold._hold_body(sb.unpack_movie(movie)[1])
    finally:
        hold._change = real
    return seen[0]


def _methods(movie):
    """{method: [(offset, instruction, operand)]} of ScoreClock, and every method of the movie, for the logo's outline."""
    abc = _abc(movie)
    names, methods, bodies = hold._parse(abc)
    doubles, pool = hold._doubles(abc), hold._pool(abc)
    r = hold._Reader(abc, 4)
    ints = [0] + [r.u30() for _ in range(max(0, r.u30() - 1))]

    def rows(number):
        body, out = bodies[number], []
        for at, op, n in hold._code(abc, body):
            if op in NAMED:
                n = names[n]
            elif op == hold.PUSHSTRING:
                n = pool[n]
            elif op == hold.PUSHDOUBLE:
                n = doubles[n]
            elif op == hold.PUSHBYTE:
                n = struct.unpack_from('b', abc, body[1] + at + 1)[0]
            elif op == hold.PUSHSHORT:
                n = n - (1 << 32) if n & 0x80000000 else n
            elif op == 0x2d:
                n = ints[n]
            elif hold._OPERANDS.get(op) == 'j':
                n = at + 4 + int.from_bytes(abc[body[1] + at + 1:body[1] + at + 4], 'little', signed=True)
            out.append((at, op, n))
        return out
    return {name: rows(number) for name, number in methods.items() if name}, [rows(n) for n in bodies]


def _newest():
    return hold.versions(pathlib.Path(sb._bundled_movie_path('prime')).read_bytes())[-1]


@pytest.fixture(scope='module')
def written():
    return _methods(_newest())


class Clip:
    def __init__(self, name):
        self.name, self.children, self.visible, self.alpha, self.scaleX = name, [], True, 1.0, 1.0

    @property
    def numChildren(self):
        return len(self.children)

    def addChild(self, child):
        if child in self.children:
            self.children.remove(child)
        self.children.append(child)

    def setChildIndex(self, child, at):
        assert child in self.children and 0 <= at < len(self.children)
        self.children.remove(child)
        self.children.insert(at, child)


class Movie:
    """Just enough of the movie to run the face's own instructions: the puck's face, its disc and the four faces."""

    def __init__(self, methods, instant=False):
        self.methods, self.tweens = methods, []
        self.values = {name: Clip(name) for name in ('_puckFace', '_facePrime', '_faceGoal', '_facePP', '_faceShow', '_ppTime')}
        self.values.update(_instant=instant, _nextFace=None, _face=None, EASE_IN=1)
        self.disc = Clip('disc')
        face = self['_puckFace']
        for name in (self.disc, self['_facePrime'], self['_faceGoal']):
            face.addChild(name)
        rows = methods['buildPuck']                      # from the time joining the power play face to the next face
        begin = next(i for i, x in enumerate(rows) if x[1:] == (0x61, 'matrix')) + 1
        end = next(i for i, x in enumerate(rows) if x[1:] == (0x5e, '_faceShow'))
        self.run(rows[begin:end], [])
        face.addChild(self['_faceShow'])

    def __getitem__(self, name):
        return self.values[name]

    def stopTweens(self, clip):
        self.tweens = [t for t in self.tweens if t[0] is not clip]

    def tween(self, clip, prop, to, *rest):
        self.tweens.append((clip, prop, to, rest))

    def call(self, name, *args):
        if name in self.methods:
            if name == 'stopTweens':
                return self.stopTweens(*args)
            if name == 'tween':
                return self.tween(*args)
            return self.run(self.methods[name], list(args))
        raise AssertionError(name)

    def run(self, rows, args):
        local = [self] + args + [0] * 8
        where = {at: i for i, (at, _op, _n) in enumerate(rows)}
        stack, i = [], 0

        def take(count):
            found = stack[len(stack) - count:]
            del stack[len(stack) - count:]
            return found
        maths = {hold.ADD: lambda a, b: a + b, hold.SUBTRACT: lambda a, b: a - b, hold.MULTIPLY: lambda a, b: a * b,
                 hold.DIVIDE: lambda a, b: a / b, hold.EQUALS: lambda a, b: a == b}
        while i < len(rows):
            _at, op, n = rows[i]
            i += 1
            if 0xd0 <= op <= 0xd3:
                stack.append(local[op - 0xd0])
            elif op in (0x30, 0xef, 0xf0, 0xf1):
                if op == 0x30:
                    stack.pop()
            elif op == 0x60:
                stack.append(self.values[n])
            elif op in (0x5d, 0x5e):
                stack.append(self)
            elif op in (hold.PUSHSTRING, hold.PUSHBYTE, hold.PUSHSHORT, hold.PUSHDOUBLE):
                stack.append(n)
            elif op in (hold.PUSHTRUE, hold.PUSHFALSE, hold.PUSHNULL):
                stack.append({hold.PUSHTRUE: True, hold.PUSHFALSE: False, hold.PUSHNULL: None}[op])
            elif op in maths:
                a, b = take(2)
                stack.append(maths[op](a, b))
            elif op == 0x66:
                stack.append(getattr(stack.pop(), n))
            elif op == 0x61:
                target, value = take(2)
                if target is self:
                    self.values[n] = value
                else:
                    setattr(target, n, value)
            elif op in (0x46, 0x4f):
                count = {'addChild': 1, 'setChildIndex': 2, 'stopTweens': 1, 'setFace': 1, 'tween': 7}[n]
                params = take(count)
                target = stack.pop()
                result = self.call(n, *params) if target is self else getattr(target, n)(*params)
                if op == 0x46:
                    stack.append(result)
            elif op in (hold.JUMP, hold.IFTRUE, hold.IFFALSE, hold.IFEQ, hold.IFNE):
                if op == hold.JUMP:
                    go = True
                elif op in (hold.IFTRUE, hold.IFFALSE):
                    go = bool(stack.pop()) == (op == hold.IFTRUE)
                else:
                    a, b = take(2)
                    go = (a == b) == (op == hold.IFEQ)
                if go:
                    i = where[n]
            elif op == hold.RETURNVOID:
                return None
            else:
                raise AssertionError(hex(op))
        return None

    def showing(self):
        """The face that is on top of the disc and visible."""
        above = self['_puckFace'].children[self['_puckFace'].children.index(self.disc) + 1:]
        return [c.name for c in above if c.visible and c.name in ('_facePrime', '_faceGoal', '_facePP', '_faceShow')]

    def waiting(self):
        """The power play face: drawn all the time, under the disc and as good as clear while another face is up."""
        face, pp = self['_puckFace'].children, self['_facePP']
        assert pp.visible and face.index(pp) < face.index(self.disc) and pp.alpha <= 1 / 256
        assert self['_puckFace'].scaleX == 1 or self.tweens


@pytest.mark.parametrize('face,name', [('prime', '_facePrime'), ('goal', '_faceGoal'), ('show', '_faceShow')])
def test_another_face_leaves_the_power_play_drawn_under_the_disc(written, face, name):
    movie = Movie(written[0])
    movie.waiting()                                      # already before the first power play
    movie.call('setFace', face)
    assert movie.showing() == [name]
    movie.waiting()


@pytest.mark.parametrize('before', ['prime', 'goal', 'show'])
def test_a_penalty_puts_the_power_play_up_at_once_and_it_can_go_back(written, before):
    movie = Movie(written[0])
    movie.call('setFace', before)
    movie.call('flipTo', 'goal' if before != 'goal' else 'prime', 0)       # a turn is under way when the call comes
    movie.call('flipTo', 'pp', 0)
    assert movie.showing() == ['_facePP'] and movie['_facePP'].alpha == 1
    assert movie.tweens == [] and movie['_puckFace'].scaleX == 1 and movie['_nextFace'] is None
    movie.call('setFace', 'prime')                       # the power play is over
    assert movie.showing() == ['_facePrime']
    movie.waiting()


def test_other_turns_still_turn_and_the_opening_badge_still_waits(written):
    movie = Movie(written[0])
    movie.call('setFace', 'show')
    movie.call('flipTo', 'prime', 0)
    assert movie.showing() == ['_faceShow'] and [t[:3] for t in movie.tweens] == [(movie['_puckFace'], 'scaleX', 0)]
    movie.call('flipTo', 'pp', 2.5)                      # after the badge has had its time
    assert movie.showing() == ['_faceShow'] and movie['_nextFace'] == 'pp' and len(movie.tweens) == 1


def test_no_text_is_made_when_a_power_play_begins(written):
    for name in ('showWarning', 'warningChanged', 'drawPP', 'updatePowerplayTime', 'flipTo', 'flipMid', 'setFace', 'runAction'):
        calls = {n for _at, op, n in written[0][name] if op in NAMED}
        assert not calls & {'italic', 'TextField'}, name


def test_the_time_is_written_before_the_face_comes_up(written):
    calls = [n for _at, op, n in written[0]['warningChanged'] if op in (0x46, 0x4f)]
    assert calls.index('drawPP') < calls.index('flipTo') and calls.index('drawPP') < calls.index('setFace')


def _value(rows, known):
    """The stack after a straight run of arithmetic."""
    stack = []
    for _at, op, n in rows:
        if op in (hold.PUSHBYTE, hold.PUSHSHORT, hold.PUSHDOUBLE, 0x2d):
            stack.append(n)
        elif op == hold.GETLEX:
            stack.append(known[n])
        elif op == hold.FINDPROPSTRICT:
            stack.append(None)
        elif op == hold.CALLPROPERTY:
            size = stack.pop()
            stack[-1] = -size * 0.6 - 2                  # capTop
        elif op == hold.NEGATE:
            stack.append(-stack.pop())
        elif op in (hold.ADD, hold.MULTIPLY, hold.DIVIDE):
            b, a = stack.pop(), stack.pop()
            stack.append(a + b if op == hold.ADD else a * b if op == hold.MULTIPLY else a / b)
        else:
            raise AssertionError(hex(op))
    return stack


def test_label_and_time_are_apart_and_inside_the_circle_at_the_usual_sizes(written):
    known = {'PUCK_R': 57, 'S_PP_TIME': 27}

    def y_of(method, target):
        rows = [x for x in written[0][method]]
        begin = next(i for i, x in enumerate(rows) if x[1:] == (hold.GETLEX, target) and rows[i + 1][1:] == (hold.GETLEX, 'PUCK_R'))
        end = next(i for i in range(begin, len(rows)) if rows[i][1:] == (hold.SETPROPERTY, 'y'))
        return _value(rows[begin + 1:end], known)[-1]
    label = y_of('buildPuck', '_ppLabel')
    time = y_of('drawPP', '_ppTimeText') + 27 * 0.6 + 2
    assert -(57 - RING) < label - CAP * 13 / 2 and label + CAP * 13 / 2 < time - CAP * 27 / 2 and time + CAP * 27 / 2 < 57 - RING


def _logo_bottom(every):
    """The lowest point of the "prime" outline in its own units (1920 wide), from its list of moves, lines and curves."""
    for rows in every:
        for i, (_at, op, n) in enumerate(rows):
            if op in (0x61, 0x68) and n == 'PRIME_WORD':
                first = max((j for j in range(i) if rows[j][1] in (0x61, 0x68)), default=-1) + 1
                stack = []
                for _a, o, v in rows[first:i]:
                    if o in (hold.PUSHBYTE, hold.PUSHSHORT, hold.PUSHDOUBLE, 0x2d):
                        stack.append(v)
                    elif o in (hold.PUSHNULL, hold.PUSHSTRING):
                        stack.append(None)
                    elif o == hold.NEWARRAY:
                        stack[len(stack) - v:] = [stack[len(stack) - v:]]
                ys = []
                for _colour, path in (shape[::2] for shape in stack[-1]):
                    at = 0
                    while at < len(path):
                        size = {1: 2, 2: 2, 3: 4}[path[at]]
                        ys += path[at + 2:at + 1 + size:2]
                        at += 1 + size
                return max(ys)
    raise AssertionError('no logo')


@pytest.mark.parametrize('puck', [35, 45, 57, 70, 90])
def test_the_badge_logo_is_above_the_three_lines(written, puck):
    known = {'PUCK_R': puck}
    methods, every = written
    rows = methods['buildShowFace']
    plain = [x[1:] for x in rows]
    start = plain.index((hold.GETLEX, 'PRIME_WORD'))
    end = next(i for i in range(start, len(rows)) if plain[i] == (hold.CALLPROPVOID, 'drawArt'))
    ty = _value(rows[end - 5:end - 1], known)[-1]        # -PUCK_R * 0.8
    bottom = ty + _logo_bottom(every) * puck * 0.62 / 1920               # the movie makes it 0.62 of the puck wide
    lines = next(i for i, x in enumerate(rows) if x[1] == hold.NEWARRAY)
    begin = next(i for i in range(lines, 0, -1) if rows[i][1] == hold.CALLPROPVOID) + 1
    y = _value(rows[begin:lines], known)
    size = _value(rows[plain.index((hold.GETLEX, 'FONT_HEAVY')) + 1:plain.index((hold.GETLEX, 'L_SHOW'))], known)[-1]
    assert bottom < y[0] - CAP * size / 2
    assert y[0] + CAP * size / 2 < y[1] - CAP * size / 2 and y[1] + CAP * size / 2 < y[2] - CAP * size / 2
    assert y[2] + CAP * size / 2 < puck * 0.56           # the NHL shield starts there


def test_it_is_changed_once_only_prime_and_nothing_odd_is_touched():
    prime = pathlib.Path(sb._bundled_movie_path('prime')).read_bytes()
    espn = pathlib.Path(sb._bundled_movie_path('espn')).read_bytes()
    newest = _newest()
    assert hold.versions(newest) == (newest,) * 5
    for change in (hold.steady, hold.place):
        assert change(prime) != prime and change(newest) == newest and change(espn) == espn
    redrawn = hold.versions(prime)[3]
    assert hold.steady(redrawn) == redrawn               # that one has copies of the label's instructions


def test_the_preview_shows_the_same_badge():
    preview = pathlib.Path(sb.PREVIEW_ASSET_DIR, 'prime.swf').read_bytes()
    assert hold.place(b'GFX' + preview[3:]) == b'GFX' + preview[3:]
