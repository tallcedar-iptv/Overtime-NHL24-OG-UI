"""Where the Prime circle's words come out, worked out from the movie's own instructions (suite_scorehold.place).

The game draws the power play label and time higher than the movie places them: in screenshots of the game the label was
about 1.2 of its text size too high and the time about 1.0 of its. A browser player draws them where the movie says.
Both cases are checked. None of this is proven in the game."""
import pathlib
import struct

import pytest

from overtime_roster.app import suite_scorebug as sb
from overtime_roster.app import suite_scorehold as hold

LIFT_LABEL, LIFT_TIME = 1.2, 1.0         # of the text size, measured in the player's screenshots
CAP = 0.7                                # height of a capital, of the text size
RING = 7                                 # the power play ring is this far inside the puck


def _abc(movie):
    seen = []
    real, hold._change = hold._change, lambda abc: seen.append(abc)
    try:
        hold._hold_body(sb.unpack_movie(movie)[1])
    finally:
        hold._change = real
    return seen[0]


def _methods(movie):
    """{method: [(instruction, operand)]} of ScoreClock, and every method of the movie, for the logo's outline."""
    abc = _abc(movie)
    every, real = [], hold._traits

    def spy(r, names):
        found = real(r, names)
        every.extend(found.values())
        return found
    hold._traits = spy
    try:
        names, methods, bodies = hold._parse(abc)
    finally:
        hold._traits = real
    doubles = hold._doubles(abc)
    r = hold._Reader(abc, 4)
    ints = [0] + [r.u30() for _ in range(max(0, r.u30() - 1))]

    def rows(number):
        body, out = bodies[number], []
        for at, op, n in hold._code(abc, body):
            if op in (0x04, 0x46, 0x4f, 0x5d, 0x5e, 0x60, 0x61, 0x66, 0x68):
                n = names[n]
            elif op == hold.PUSHDOUBLE:
                n = doubles[n]
            elif op == hold.PUSHBYTE:
                n = struct.unpack_from('b', abc, body[1] + at + 1)[0]
            elif op == hold.PUSHSHORT:
                n = n - (1 << 32) if n & 0x80000000 else n
            elif op == 0x2d:
                n = ints[n]
            out.append((op, n))
        return out
    return {name: rows(number) for name, number in methods.items() if name}, [rows(n) for n in bodies]


def _run(rows, known):
    """The stack after a straight run of arithmetic."""
    stack = []
    for op, n in rows:
        if op in (hold.PUSHBYTE, hold.PUSHSHORT, hold.PUSHDOUBLE, 0x2d):
            stack.append(n)
        elif op == hold.GETLEX:
            stack.append(known[n])
        elif op == hold.FINDPROPSTRICT:
            stack.append(None)
        elif op == hold.CALLPROPERTY:
            args = [stack.pop() for _ in range(1 if n == 'capTop' else 2)]
            stack.pop()
            stack.append(-args[0] * 0.6 - 2 if n == 'capTop' else {'max': max, 'min': min}[n](*args))
        elif op == hold.NEGATE:
            stack.append(-stack.pop())
        elif op in (hold.ADD, hold.SUBTRACT, hold.MULTIPLY, hold.DIVIDE):
            b, a = stack.pop(), stack.pop()
            stack.append(a + b if op == hold.ADD else a - b if op == hold.SUBTRACT else a * b if op == hold.MULTIPLY else a / b)
        else:
            raise AssertionError(hex(op))
    return stack


def _value_of_y(rows, target):
    """What is put into `target`.y."""
    start = next(i for i, x in enumerate(rows) if x == (hold.GETLEX, target)
                 and rows[i + 1] in ((hold.GETLEX, 'PUCK_R'), (hold.GETLEX, 'Math')))
    end = next(i for i in range(start, len(rows)) if rows[i] == (hold.SETPROPERTY, 'y'))
    return _run(rows[start + 1:end], KNOWN)[-1]


KNOWN = {}


def _know(puck, label, time):
    KNOWN.clear()
    KNOWN.update(PUCK_R=puck, S_PP_LABEL=label, S_PP_TIME=time, Math='Math')


SIZES = [(57, 13, 27), (57, 8, 12), (57, 20, 36), (57, 30, 50), (45, 13, 27), (90, 13, 27), (90, 30, 50)]


@pytest.fixture(scope='module')
def written():
    movie = pathlib.Path(sb._bundled_movie_path('prime')).read_bytes()
    return _methods(hold.versions(movie)[-1])


@pytest.mark.parametrize('puck,label,time', SIZES)
@pytest.mark.parametrize('lift', [1, 0], ids=['as the game draws it', 'as the movie says'])
def test_power_play_label_is_above_the_time_and_both_are_in_the_circle(written, puck, label, time, lift):
    _know(puck, label, time)
    methods = written[0]
    label_at = _value_of_y(methods['buildPuck'], '_ppLabel') - lift * LIFT_LABEL * label
    time_at = _value_of_y(methods['drawPP'], '_ppTimeText') + time * 0.6 + 2 - lift * LIFT_TIME * time
    assert label_at + CAP * label / 2 < time_at - CAP * time / 2
    if lift:                                             # where the game draws it
        assert label_at - CAP * label / 2 > -(puck - RING) and time_at + CAP * time / 2 < puck - RING
    elif (label, time) == (13, 27):                      # a player that draws as told: the usual sizes stay inside the puck
        assert label_at - CAP * label / 2 > -puck and time_at + CAP * time / 2 < puck


@pytest.mark.parametrize('method', ['runAction', 'setFace'])
def test_the_label_drawn_again_is_placed_as_the_first_one(written, method):
    _know(57, 13, 27)
    methods = written[0]
    assert _value_of_y(methods[method], '_ppLabel') == _value_of_y(methods['buildPuck'], '_ppLabel')


def _logo_height(every):
    """The height of the "prime" outline in its own units (1920 wide), from the movie's list of moves, lines and curves."""
    for rows in every:
        for i, (op, n) in enumerate(rows):
            if op in (0x61, 0x68) and n == 'PRIME_WORD':
                first = max((j for j in range(i) if rows[j][0] in (0x61, 0x68)), default=-1) + 1
                stack = []
                for o, v in rows[first:i]:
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
                return min(ys), max(ys)
    raise AssertionError('no logo')


@pytest.mark.parametrize('puck', [35, 45, 57, 70, 90])
def test_the_badge_logo_is_above_the_three_lines(written, puck):
    _know(puck, 13, 27)
    methods, every = written
    rows = methods['buildShowFace']
    start = rows.index((hold.GETLEX, 'PRIME_WORD'))
    end = next(i for i in range(start, len(rows)) if rows[i] == (hold.CALLPROPVOID, 'drawArt'))
    width = puck * 0.62                                  # the movie keeps it in a local
    ty = _run(rows[end - 5:end - 1], KNOWN)[-1]          # -PUCK_R * 0.8
    assert rows[start + 1][0] in (0x62, 0xd0, 0xd1, 0xd2, 0xd3)
    bottom = ty + _logo_height(every)[1] * width / 1920
    lines = rows.index((hold.NEWARRAY, 3))
    begin = next(i for i in range(lines, 0, -1) if rows[i][0] == hold.CALLPROPVOID) + 1
    y = _run(rows[begin:lines], KNOWN)
    font = rows.index((hold.GETLEX, 'FONT_HEAVY'))
    size = _run(rows[font + 1:rows.index((hold.GETLEX, 'L_SHOW'))], KNOWN)[-1]
    assert bottom < y[0] - CAP * size / 2
    assert y[0] + CAP * size / 2 < y[1] - CAP * size / 2 and y[1] + CAP * size / 2 < y[2] - CAP * size / 2
    assert y[2] + CAP * size / 2 < puck * 0.56           # the NHL shield starts there


def test_it_is_placed_once_only_prime_and_nothing_odd_is_touched():
    prime = pathlib.Path(sb._bundled_movie_path('prime')).read_bytes()
    espn = pathlib.Path(sb._bundled_movie_path('espn')).read_bytes()
    placed = hold.place(prime)
    assert placed != prime and hold.place(placed) == placed and hold.place(espn) == espn
    newest = hold.versions(prime)[-1]
    assert hold.versions(newest) == (newest,) * 5 and hold.place(newest) == newest
    old_redrawn = hold.versions(prime)[3]
    assert hold.place(old_redrawn) == old_redrawn        # a redrawn movie has copies of the label's instructions
