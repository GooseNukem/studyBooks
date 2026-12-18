"""Lesson content for the Python study book. Notes are keyed by 1-based line number.
A note can be a list: one entry per time that line runs."""


def P(t, intro, code, q, ch, ans, why, notes=None, chk="last"):
    return dict(t=t, intro=intro, code=code, q=q, ch=ch, ans=ans, why=why, notes=notes or {}, chk=chk)


CHAPTERS = [
dict(id="builtins", t="Built-in types and their methods", new=True,
 notes=["Python - Data Types", "Python - Data Type Methods", "Python - Collections and Other Common Types"],
 blurb="A tour of every built-in type: numbers, None, str, bytes, list, tuple, range, dict, set, plus deque, defaultdict, namedtuple, Decimal and Fraction. The methods you use most, and the trap in each one.",
 pages=[
  P("int has no size limit", "Python ints never overflow. Division has a surprise for negative numbers.",
    """
    big = 2 ** 70
    print(big)
    print(7 // 2, -7 // 2, -7 % 2)
    """, "What does the last print line show?", ["3 -3 -1", "3 -4 1", "3 -3 1"], 1,
    "An int grows as big as memory allows, so 2 ** 70 is exact. // rounds down toward minus infinity, not toward zero, so -7 // 2 is -4. % follows: the result takes the sign of the divisor, so -7 % 2 is 1. C and Go round toward zero and give -3 and -1.",
    {1: "No overflow: an int is as big as it needs to be.", 3: "// rounds down, toward minus infinity."}),
  P("float is not exact", "A float stores the nearest binary fraction, and round() has its own rule.",
    """
    import math
    print(0.1 + 0.2 == 0.3)
    print(math.isclose(0.1 + 0.2, 0.3))
    print(round(2.5), round(3.5))
    """, "What does the last print line show?", ["3 4", "2 4", "2 3"], 1,
    "0.1 and 0.2 have no exact binary form, so their sum is 0.30000000000000004. Compare floats with math.isclose. round() uses banker's rounding: a value exactly halfway goes to the even neighbour, so 2.5 becomes 2 and 3.5 becomes 4.",
    {2: "False: the sum is 0.30000000000000004.", 3: "isclose allows a tiny relative difference.", 4: "Halfway values round to the even number."}),
  P("complex is built in", "Write j for the imaginary part.",
    """
    z = 3 + 4j
    print(z.real, z.imag, abs(z))
    print(z.conjugate())
    """, "What does the first print line show?", ["3 4 5", "3.0 4.0 5.0", "3 4 7"], 1,
    "A complex number holds two floats, .real and .imag, so they print as 3.0 and 4.0. abs() gives the distance from zero: the square root of 3*3 + 4*4, which is 5.0. conjugate() is a method; real and imag are attributes, with no brackets.",
    {1: "3 + 4j is one complex value.", 2: "real and imag are floats, so they print with .0."}, chk="first"),
  P("What counts as false", "if x: asks bool(x). Guess which values are false.",
    """
    values = [0, 0.0, "", [], {}, None, "0", [0], " "]
    flags = [bool(v) for v in values]
    print(flags)
    """, "What does the print line show?",
    ["[False, False, False, False, False, False, True, True, True]",
     "[False, False, False, False, False, False, False, False, True]",
     "[False, False, False, False, False, False, False, True, True]"], 0,
    "Zero of any number type, empty containers and None are false. Everything else is true, including the string '0', a list holding a 0, and a string with one space. To test for None, write x is None, because if x: also fails for 0 and ''.",
    {2: "bool() on each value: the rule is 'zero, empty or None is false'."}),
  P("None is one object", "A function with no return statement returns None.",
    """
    def find(items, x):
        for i, v in enumerate(items):
            if v == x:
                return i

    r = find([5, 6], 7)
    print(r, r is None, type(r).__name__)
    """, "What does the print line show?", ["None True NoneType", "-1 False int", "None True None"], 0,
    "When a function runs off its end, it returns None. There is only one None object, of type NoneType, so is None is the right test. Unlike str.find, which returns -1, this function signals 'not found' with None.",
    {6: "The loop ended without a match, so find returned None.", 7: "is checks it is the one None object."}),
  P("split() and split(' ') differ", "Two calls that look the same.",
    """
    s = "a  b "
    print(s.split())
    print(s.split(" "))
    """, "What does the last print line show?", ["['a', 'b']", "['a', '', 'b', '']", "['a', ' ', 'b', ' ']"], 1,
    "split() with no argument splits on any run of whitespace and drops empty pieces. split(' ') cuts at every single space, so two spaces give an empty string between them, and a trailing space gives one at the end.",
    {2: "Any run of whitespace is one cut. No empty strings.", 3: "Every space is a cut, so empty strings appear."}),
  P("find returns -1, index raises", "Two ways to search a string.",
    """
    s = "hello"
    print(s.find("l"), s.find("z"))
    print(s.index("z"))
    """, "What happens on line 3?", ["It prints -1", "ValueError: substring not found", "It prints None"], 1,
    "find() returns the first position, or -1 when the text is missing. index() does the same search but raises ValueError instead. Careful: -1 is a valid index in Python (the last character), so a find() result used unchecked hides the bug.",
    {2: "find gives 2 for the first 'l', and -1 for no 'z'."}),
  P("join wants strings", "str.join builds one string from many.",
    """
    parts = ["a", "b", "c"]
    print("-".join(parts))
    nums = [1, 2, 3]
    print("-".join(nums))
    """, "What happens on line 4?", ["It prints 1-2-3", "TypeError: sequence item 0: expected str instance, int found", "It prints [1, 2, 3]"], 1,
    "join is a method on the separator string, and every item must already be a str. It never converts for you. Write '-'.join(str(n) for n in nums), or '-'.join(map(str, nums)).",
    {2: "The separator goes between the items, not after the last one."}),
  P("f-strings format values", "The part after the colon is a format spec.",
    """
    pi = 3.14159
    n = 42
    big = 1234567
    print(f"{pi:.2f}|{n:05d}|{'hi':>4}|{big:,}")
    """, "What does the print line show?", ["3.14|00042|  hi|1,234,567", "3.14159|42|hi|1234567", "3.14|42000|hi  |1.234.567"], 0,
    ".2f rounds to 2 decimals. 05d pads an int with zeros to width 5. >4 right-aligns in width 4 (< left-aligns, ^ centres). A comma adds thousands separators. The same specs work in format() and str.format().",
    {4: "Each {value:spec} is formatted on its own, then joined."}),
  P("str and bytes", "Text is str; what goes over a wire or into a file is bytes.",
    """
    s = "café"
    b = s.encode("utf-8")
    print(len(s), len(b))
    print(b[0], b.decode("utf-8") == s)
    """, "What does the last print line show?", ["c True", "99 True", "b'c' True"], 1,
    "encode turns characters into bytes; decode turns them back. len(s) counts characters (4) but len(b) counts bytes (5), because é takes two bytes in UTF-8. Indexing bytes gives an int from 0 to 255, here 99, the code for 'c'.",
    {2: "encode gives a bytes object.", 3: "4 characters, but 5 bytes: é needs two.", 4: "One byte is an int, not a one-letter bytes."}),
  P("bytearray can change", "bytes is fixed, like str. bytearray is its changeable twin.",
    """
    data = bytearray(b"cat")
    data[0] = ord("b")
    data.append(ord("s"))
    frozen = bytes(data)
    print(frozen)
    """, "What does the print line show?", ["b'bats'", "bytearray(b'bats')", "b'cats'"], 0,
    "A bytearray supports item assignment, append and extend, like a list of small ints. Each item is an int, so you assign ord('b'), not 'b'. bytes(data) makes a fixed copy, which prints as b'bats'.",
    {2: "Change one byte in place.", 3: "append takes one int from 0 to 255.", 4: "A fixed bytes copy."}),
  P("memoryview shares, it does not copy", "A slice of a memoryview is a window onto the same memory.",
    """
    data = bytearray(b"abcdef")
    view = memoryview(data)[2:4]
    view[0] = ord("X")
    print(data)
    """, "What does the print line show?", ["bytearray(b'abcdef')", "bytearray(b'abXdef')", "bytearray(b'Xbcdef')"], 1,
    "Slicing a bytearray copies it, but slicing a memoryview does not: view looks at bytes 2 and 3 of data. Writing view[0] writes data[2]. This is how large binary data is processed without copying it.",
    {2: "view is a window onto data[2:4]. No bytes were copied.", 3: "view[0] is data[2]."}),
  P("append adds one, extend adds many", "Three ways to add to a list.",
    """
    nums = [1, 2]
    nums.append([3, 4])
    nums.extend([5, 6])
    nums.insert(0, 0)
    print(nums)
    """, "What does the print line show?", ["[0, 1, 2, [3, 4], 5, 6]", "[0, 1, 2, 3, 4, 5, 6]", "[1, 2, [3, 4], [5, 6], 0]"], 0,
    "append adds its argument as one item, even if that item is a list. extend adds each item of what you give it. insert(i, x) puts x before position i. All three change the list in place and return None.",
    {2: "One new item: the whole list [3, 4].", 3: "Two new items: 5 and 6.", 4: "0 goes in front of position 0."}),
  P("* repeats the arrow, not the list", "A quick 2 by 2 grid that goes wrong.",
    """
    grid = [[0] * 2] * 2
    grid[0][0] = 1
    print(grid)
    safe = [[0] * 2 for _ in range(2)]
    safe[0][0] = 1
    print(safe)
    """, "What does the first print line show?", ["[[1, 0], [0, 0]]", "[[1, 0], [1, 0]]", "[[1, 1], [0, 0]]"], 1,
    "* copies the items of a list, and here the item is an arrow to one inner list. Both rows are the same list, so a change through grid[0] shows in grid[1]. A comprehension builds a new inner list on each pass.",
    {1: "Two arrows to ONE inner list.", 2: "Both rows point at this one list.", 4: "The comprehension makes two separate inner lists."}, chk="first"),
  P("sorted with a key", "Capital letters sort before lowercase ones.",
    """
    words = ["pear", "Fig", "apple"]
    print(sorted(words))
    print(sorted(words, key=str.lower))
    print(sorted(words, key=len, reverse=True))
    """, "What does the first print line show?", ["['apple', 'Fig', 'pear']", "['Fig', 'apple', 'pear']", "['pear', 'Fig', 'apple']"], 1,
    "Strings compare by character code, and every capital letter comes before every lowercase one. key= gives sorted a function to call on each item first: str.lower ignores case, len sorts by length. sorted returns a new list; list.sort sorts in place.",
    {2: "'F' has a smaller code than 'a', so Fig is first.", 3: "Compare lowercased copies; the originals are returned.", 4: "Longest first."}, chk="first"),
  P("Tuples unpack", "A tuple is a fixed group of values. Unpacking pulls them apart.",
    """
    point = (3, 4)
    x, y = point
    x, y = y, x
    first, *rest = (1, 2, 3, 2)
    print(x, y, rest, (1, 2, 3, 2).count(2))
    """, "What does the print line show?", ["4 3 [2, 3, 2] 2", "3 4 (2, 3, 2) 2", "4 3 [2, 3, 2] 1"], 0,
    "x, y = y, x builds the tuple (y, x) first, then unpacks it, so the swap needs no temporary variable. A starred name collects the rest as a list, even when the source is a tuple. Tuples have only two methods, count and index, because they cannot change.",
    {2: "Unpacking: the counts must match.", 3: "The right side is built first, so this swaps.", 4: "*rest takes everything left, as a list."}),
  P("range is lazy", "A range stores start, stop and step, not the numbers.",
    """
    r = range(0, 10, 3)
    print(r, len(r), r[-1], 9 in r)
    print(list(r))
    """, "What does the first print line show?", ["range(0, 10, 3) 4 9 True", "[0, 3, 6, 9] 4 9 True", "range(0, 10, 3) 3 9 False"], 0,
    "range is a sequence that computes its items when asked, so range(10 ** 12) costs no memory. It still supports len, indexing and in, and in is worked out with arithmetic, not a search. list(r) makes the actual numbers.",
    {1: "Only three numbers are stored: start, stop, step.", 3: "Now the numbers exist, in a list."}, chk="first"),
  P("Dict views stay live", "keys(), values() and items() are windows onto the dict.",
    """
    prices = {"tea": 2}
    keys = prices.keys()
    prices["cake"] = 3
    print(list(keys))
    print(list(prices.items()))
    """, "What does the first print line show?", ["['tea']", "['tea', 'cake']", "['cake', 'tea']"], 1,
    "keys() returns a view, not a copy, so it sees keys added later. Dicts keep insertion order, so 'tea' stays first. items() gives (key, value) tuples, which is what for k, v in d.items() unpacks.",
    {2: "keys is a view onto prices, not a copy.", 3: "Adding a key: the view sees it too."}, chk="first"),
  P("Merging dicts: the right side wins", "| merges two dicts; pop takes a default.",
    """
    a = {"x": 1, "y": 2}
    b = {"y": 20, "z": 3}
    print(a | b)
    a.update(b)
    print(a.pop("x"), a.pop("q", 0), a)
    """, "What does the last print line show?", ["1 0 {'y': 20, 'z': 3}", "1 None {'y': 20, 'z': 3}", "KeyError: 'q'"], 0,
    "In a | b and a.update(b), a key in both takes b's value. | builds a new dict; update changes a in place. pop(key) removes the key and returns its value, and raises KeyError if it is missing, unless you pass a default.",
    {3: "A new dict. 'y' takes the value from b.", 4: "update changes a itself.", 5: "pop removes and returns. The default 0 avoids a KeyError."}),
  P("Don't resize a dict while you loop over it", "Delete the items that are out of stock.",
    """
    stock = {"tea": 0, "cake": 2}
    for item in stock:
        if stock[item] == 0:
            del stock[item]
    """, "What happens?", ["stock is {'cake': 2}", "RuntimeError: dictionary changed size during iteration", "KeyError: 'tea'"], 1,
    "The loop walks the dict's own entries, so adding or deleting keys under it is not allowed. Loop over a copy of the keys, for item in list(stock), or build a new dict: {k: v for k, v in stock.items() if v}.",
    {4: "The delete works, but the loop's next step will fail."}),
  P("{} is a dict, set() is a set", "Sets hold unique items and do set algebra.",
    """
    empty = {}
    s = set()
    print(type(empty).__name__, type(s).__name__)
    a = {1, 2, 3}
    b = {2, 3, 4}
    print(a & b, a | b, a - b, a ^ b)
    """, "What does the first print line show?", ["set set", "dict set", "dict dict"], 1,
    "Empty braces were taken by dicts first, so an empty set is written set(). & is the items in both, | is the items in either, - is the items in a but not b, and ^ is the items in exactly one. The second line prints {2, 3} {1, 2, 3, 4} {1} {1, 4}.",
    {1: "Empty braces make a dict.", 4: "Braces with items and no colons make a set.", 6: "Set algebra builds new sets."}, chk="first"),
  P("Remove duplicates, keep the order", "set() removes duplicates but forgets the order.",
    """
    nums = [3, 1, 3, 2, 1]
    print(len(set(nums)))
    print(list(dict.fromkeys(nums)))
    """, "What does the last print line show?", ["[1, 2, 3]", "[3, 1, 2]", "[3, 1, 3, 2, 1]"], 1,
    "A set keeps one of each item but has no order you can rely on. Dict keys are unique and keep insertion order, so dict.fromkeys(nums) keeps the first time each value appears. Membership tests (x in s) on a set or dict are fast, unlike on a list.",
    {2: "3 unique values.", 3: "The keys of a dict: unique, in first-seen order."}),
  P("frozenset can be a key", "A set can change, so it can't be a dict key. A frozenset can't change.",
    """
    roads = {}
    roads[frozenset({1, 2})] = "A1"
    print(roads[frozenset({2, 1})])
    roads[{3, 4}] = "B7"
    """, "What happens on line 4?", ["roads gets a second key", "TypeError: unhashable type: 'set'", "KeyError: {3, 4}"], 1,
    "Dict keys must be hashable, which means they cannot change. frozenset is the fixed version of set, so it works as a key, and {1, 2} equals {2, 1}, so the lookup on line 3 finds 'A1'. A road between towns 1 and 2 has no direction, which is why a frozenset fits.",
    {2: "The key is a frozenset: it can never change.", 3: "Order does not matter: {2, 1} == {1, 2}."}),
  P("deque keeps the last n", "A deque adds and removes at both ends quickly. maxlen caps its size.",
    """
    from collections import deque
    recent = deque(maxlen=3)
    for n in range(5):
        recent.append(n)
    recent.rotate(1)
    print(recent)
    """, "What does the print line show?", ["deque([2, 3, 4], maxlen=3)", "deque([4, 2, 3], maxlen=3)", "deque([0, 1, 2, 3, 4])"], 1,
    "With maxlen set, a full deque drops an item from the far end on each append, so it keeps the last 3. rotate(1) moves the last item to the front. A deque also has appendleft and popleft, which a list does slowly, because a list must shift every item.",
    {4: ["", "", "Now it is full: 3 items.", "Full, so appending 3 drops 0 from the left.", "Appending 4 drops 1."], 5: "rotate(1): the last item moves to the front."}),
  P("defaultdict makes missing keys", "Group words by first letter, with no 'if key not in d' check.",
    """
    from collections import defaultdict
    groups = defaultdict(list)
    for word in ["ant", "bee", "ape"]:
        groups[word[0]].append(word)
    x = groups["z"]
    print(dict(groups))
    """, "What does the print line show?", ["{'a': ['ant', 'ape'], 'b': ['bee']}", "{'a': ['ant', 'ape'], 'b': ['bee'], 'z': []}", "KeyError: 'z'"], 1,
    "When a key is missing, defaultdict calls the function you gave it (here list) and stores the result. That is handy for grouping, but just reading a missing key adds it too. Use 'z' in groups or groups.get('z') to look without adding.",
    {4: ["'a' is missing, so a new empty list is made for it.", "'b' is new too.", "'a' exists: append to its list."], 5: "Only a read, but it added 'z' with an empty list."}),
  P("namedtuple: a tuple with names", "Fields by name or by position.",
    """
    from collections import namedtuple
    Point = namedtuple("Point", "x y")
    p = Point(3, 4)
    q = p._replace(x=10)
    print(p.x + p[1], q)
    """, "What does the print line show?", ["7 Point(x=10, y=4)", "7 Point(x=3, y=4)", "AttributeError: can't set attribute"], 0,
    "namedtuple makes a tuple class whose items also have names, and a readable repr. It is still a tuple: it cannot change, it unpacks, and it compares by value. _replace returns a new tuple with some fields changed. For a changeable record, use a dataclass.",
    {2: "A new class: a tuple with fields x and y.", 4: "A new tuple. p is unchanged."}),
  P("Decimal and Fraction are exact", "Two number types for when float rounding is not allowed.",
    """
    from decimal import Decimal
    from fractions import Fraction
    print(Decimal("0.1") + Decimal("0.2"))
    print(Decimal(0.1) == Decimal("0.1"))
    print(Fraction(1, 3) + Fraction(1, 6))
    """, "What do the three print lines show?", ["0.3 / True / 1/2", "0.3 / False / 1/2", "0.30000000000000004 / False / 0.5"], 1,
    "Decimal does base-10 arithmetic, which is what money needs. Build it from a string: Decimal(0.1) copies the float's binary error exactly, so it is not equal to Decimal('0.1'). Fraction keeps an exact numerator and denominator.",
    {3: "Exact decimal arithmetic: 0.3.", 4: "The float 0.1 is really 0.1000000000000000055..., and Decimal keeps all of it.", 5: "1/3 + 1/6 is exactly 1/2."}, chk="all"),
 ]),

dict(id="aliasing", t="Names, aliasing and copies", notes=["Python - Data Types"],
 blurb="A variable is a name tied to an object by an arrow. What b = a really does, and how copies differ.",
 pages=[
  P("Two names, one list", "Assignment ties a second name to the same object. Watch how many lists exist after line 2.",
    """
    a = [1, 2, 3]
    b = a
    b.append(4)
    print(a)
    """, "What does print(a) show?", ["[1, 2, 3]", "[1, 2, 3, 4]", "An error: a was never changed"], 1,
    "b = a copies the arrow, not the list. Both names point at one object, so a change made through b shows up through a. Assignment in Python never copies data.",
    {1: "The list is built, then the name a is tied to it.", 2: "b = a copies the arrow. There is still only one list.",
     3: "append changes that one list in place. Both arrows still point at it.", 4: "print(a) follows the arrow from a to the changed list."}),
  P("Equal is not the same", "Two lists can hold the same values and still be two different objects.",
    """
    a = [1, 2, 3]
    b = [1, 2, 3]
    print(a == b, a is b)
    """, "What does the print line show?", ["True True", "True False", "False False"], 1,
    "== compares contents. is asks whether two names point at the very same object. Each list literal builds a new list. Use is only for None and other singletons.",
    {1: "A list literal builds a new list.", 2: "Same values, but a second, separate list.",
     3: "== compares the values. is compares the arrows: two different objects."}),
  P("b = b + [3] versus c += [3]", "Both look like 'add 3 to the list'. Only one changes the list that a points at.",
    """
    a = [1, 2]
    b = a
    b = b + [3]
    c = a
    c += [3]
    print(a)
    """, "What does print(a) show?", ["[1, 2]", "[1, 2, 3]", "[1, 2, 3, 3]"], 1,
    "b + [3] builds a brand-new list and moves b to it, so a is untouched. c += [3] extends the existing list in place (list.__iadd__), so a sees one new 3. For tuples and strings, += always makes a new object, because they cannot change.",
    {2: "b shares the list with a.", 3: "b + [3] builds a new list, then moves the arrow from b to it. a still points at the old list.",
     4: "c now shares the original list with a.", 5: "+= on a list extends it in place. No new list, no arrow moves."}),
  P("Shallow copy", ".copy() gives you a new list. The question is what is inside it.",
    """
    grid = [[1, 2], [3, 4]]
    s = grid.copy()
    grid[0][0] = 99
    print(s[0])
    """, "What does print(s[0]) show?", ["[1, 2]", "[99, 2]", "[[1, 2], [3, 4]]"], 1,
    ".copy(), list(x) and x[:] build a new outer list, but copy the arrows inside it, not the inner lists. Change an inner list and both outer lists see it.",
    {1: "The outer list holds two arrows, one to each inner list.", 2: "A new outer list holding copies of the same two arrows. The inner lists are shared.",
     3: "This changes an inner list that s also points at."}),
  P("Deep copy", "copy.deepcopy follows every arrow and copies what it finds.",
    """
    import copy
    grid = [[1, 2], [3, 4]]
    d = copy.deepcopy(grid)
    grid[0][0] = 99
    print(d[0])
    """, "What does print(d[0]) show?", ["[1, 2]", "[99, 2]", "An error: deepcopy only works on dicts"], 0,
    "deepcopy walks the whole structure and copies every mutable object it finds, so nothing is shared. It is slower and uses more memory: use it only when nested data must be fully independent.",
    {1: "Modules are hidden in the diagram to keep it clean.", 3: "deepcopy copies the outer list and both inner lists. Nothing is shared.",
     4: "Only the inner list that grid points at changes."}),
  P("The mutable default", "A classic bug. Watch when the default list gets built.",
    """
    def add(item, bucket=[]):
        bucket.append(item)
        return bucket
    add("a")
    print(add("b"))
    """, "What does the print line show?", ["['b']", "['a', 'b']", "An error: bucket is not defined"], 1,
    "Default values are built once, when the def line runs, and stored on the function. Every call that leaves bucket out shares that one list. The fix: bucket=None, then make a new list inside the function.",
    {1: "def runs once. It builds the default list now and stores it on the function.", 2: ["The default list gets 'a'.", "Same list again: it already holds 'a'."]}),
  P("A tuple that changes", "Tuples are immutable. So what happens here?",
    """
    t = ([1, 2], "x")
    t[0].append(3)
    print(t)
    """, "What does print(t) show?", ["TypeError: tuples are immutable", "([1, 2, 3], 'x')", "([1, 2], 'x')"], 1,
    "A tuple cannot change which objects it points at, but those objects can still change. That is also why a tuple holding a list cannot be a dict key: it is not hashable.",
    {1: "The tuple holds an arrow to a list, and a string.", 2: "The tuple's arrows do not move. The list they point at changes."}),
 ]),

dict(id="methods", t="Method gotchas", notes=["Python - Data Type Methods"],
 blurb="Which methods change the object, which return a new one, and which return None.",
 pages=[
  P("sort() returns None", "A common one-liner that quietly throws your list away.",
    """
    nums = [3, 1, 2]
    nums = nums.sort()
    print(nums)
    """, "What does print(nums) show?", ["[1, 2, 3]", "None", "[3, 1, 2]"], 1,
    "list.sort() sorts in place and returns None. Assigning its result moves nums to None, and the sorted list is lost. Use nums.sort() on its own line, or nums = sorted(nums).",
    {2: "sort() sorted the list, then returned None, and nums now points at None. Nothing points at the list any more."}),
  P("Strings never change", "String methods hand you a new string.",
    """
    s = "hello"
    s.upper()
    print(s)
    """, "What does print(s) show?", ["HELLO", "hello", "None"], 1,
    "str is immutable, so every string method returns a new string. s.upper() built 'HELLO' and threw it away, because nothing was tied to it. Write s = s.upper().",
    {2: "A new string 'HELLO' was made, but no name points at it, so it is gone."}),
  P("remove() takes a value", "remove(2) does not mean 'remove index 2'.",
    """
    nums = [1, 2, 1, 2]
    nums.remove(2)
    print(nums)
    """, "What does print(nums) show?", ["[1, 1, 2]", "[1, 2, 1]", "[1, 1]"], 0,
    "remove(x) deletes the first item equal to x, searching from the left. To delete by position use del nums[i] or nums.pop(i).",
    {2: "The first 2 (at index 1) is gone."}),
  P("The trailing comma", "Parentheses alone don't make a tuple.",
    """
    a = (3)
    b = (3,)
    print(type(a).__name__, type(b).__name__)
    """, "What does the print line show?", ["tuple tuple", "int tuple", "int int"], 1,
    "The comma makes a tuple, not the parentheses. (3) is just 3 in brackets. A one-item tuple needs a trailing comma: (3,).",
    {1: "Just the int 3.", 2: "A tuple with one item."}),
  P("get and setdefault", "Two ways to handle a missing key.",
    """
    d = {"a": 1}
    x = d.get("b")
    y = d.setdefault("b", 2)
    print(x, y, d)
    """, "What does the print line show?", ["None 2 {'a': 1, 'b': 2}", "None 2 {'a': 1}", "KeyError: 'b'"], 0,
    "get() returns a default (None here) and leaves the dict alone. setdefault() adds the key with the default only if it is missing, then returns the stored value.",
    {2: "get() found no 'b', so x is None. The dict is unchanged.", 3: "setdefault() inserted 'b': 2 and returned 2."}),
 ]),

dict(id="comprehensions", t="Comprehensions and generators", notes=["Python - Comprehensions and Mapping"],
 blurb="Lists built in one line, lazy generator expressions, and where the if goes.",
 pages=[
  P("A generator runs once", "Round brackets make a generator expression, not a tuple.",
    """
    g = (x * x for x in range(3))
    first = sum(g)
    second = sum(g)
    print(first, second)
    """, "What does the print line show?", ["5 5", "5 0", "0 0"], 1,
    "A generator produces each value once, then it is exhausted. The second sum() gets an empty stream and returns 0. Use a list if you need the values twice.",
    {1: "Nothing has been computed yet. The generator just waits.", 2: "sum() pulled 0, 1 and 4 out. The generator is now finished.",
     3: "Nothing left to pull, so sum() returns 0."}),
  P("Filter if versus ternary if", "The if moves to a different place and does a different job.",
    """
    nums = [1, 2, 3, 4]
    a = [x for x in nums if x % 2 == 0]
    b = [x if x % 2 == 0 else 0 for x in nums]
    print(a, b)
    """, "What does the print line show?", ["[2, 4] [0, 2, 0, 4]", "[2, 4] [2, 4]", "[0, 2, 0, 4] [2, 4]"], 0,
    "An if at the end filters: items that fail are dropped. An if/else before the for is a ternary: every item is kept, and the expression picks its value.",
    {2: "The trailing if drops odd numbers.", 3: "The if/else before for keeps all four items and swaps odd ones for 0."}),
  P("Flattening order", "Two for clauses read in the same order as nested loops.",
    """
    m = [[1, 2], [3, 4]]
    flat = [n for row in m for n in row]
    print(flat)
    """, "What does print(flat) show?", ["[1, 2, 3, 4]", "[1, 3, 2, 4]", "[[1, 2], [3, 4]]"], 0,
    "Read the for clauses left to right as if they were nested loops: for row in m, then for n in row. The outer loop comes first.",
    {2: "Outer loop over rows, inner loop over each row's items."}),
  P("The loop variable stays inside", "Does a comprehension overwrite a variable with the same name?",
    """
    x = "outer"
    squares = [x * x for x in range(3)]
    print(x)
    """, "What does print(x) show?", ["outer", "2", "4"], 0,
    "In Python 3 a comprehension's loop variable is local to the comprehension. The x outside is untouched. A plain for loop would have overwritten it.",
    {2: "The comprehension used its own x. The global x still points at 'outer'."}),
 ]),

dict(id="functions", t="Functions as values", notes=["Python - Function Transformations", "Python - Lambdas and Anonymous Functions", "Python - Currying"],
 blurb="Closures, late binding, lazy map and partial: functions you pass around and build at run time.",
 pages=[
  P("Late binding", "Three lambdas built in a loop. What does each one remember?",
    """
    fs = [lambda: i for i in range(3)]
    results = [f() for f in fs]
    print(results)
    """, "What does print(results) show?", ["[0, 1, 2]", "[2, 2, 2]", "[0, 0, 0]"], 1,
    "A closure captures the variable, not its value at the time. All three lambdas share one i, which ends at 2. Look at the diagram: every lambda shows i = 2.",
    {1: "Three lambdas, all closing over the same i. After the loop, i is 2.", 2: "Each lambda looks up i when called: 2 every time."}),
  P("The default-argument fix", "Bind the value when the lambda is made.",
    """
    fs = [lambda i=i: i for i in range(3)]
    results = [f() for f in fs]
    print(results)
    """, "What does print(results) show?", ["[0, 1, 2]", "[2, 2, 2]", "TypeError: missing argument i"], 0,
    "Defaults are evaluated when the function is created, so each lambda stores its own copy of i in its defaults: 0, 1 and 2.",
    {1: "Each lambda stores its own default i= value. Compare with the last page."}),
  P("Closures remember", "A function that builds functions.",
    """
    def multiplier(factor):
        def mul(x):
            return x * factor
        return mul
    double = multiplier(2)
    triple = multiplier(3)
    print(double(5), triple(5))
    """, "What does the print line show?", ["10 15", "15 15", "10 10"], 0,
    "Each call to multiplier makes a new mul function with its own closure cell for factor. The outer frame is gone, but the cell lives on inside the function object.",
    {2: "def builds a new mul that closes over this call's factor.", 4: "multiplier returns the inner function. Its frame closes, but factor survives in mul's closure.",
     5: "double is a mul with factor = 2.", 6: "triple is a separate mul with factor = 3."}),
  P("map is lazy", "map() returns an iterator, not a list.",
    """
    m = map(str.upper, ["a", "b"])
    one = list(m)
    two = list(m)
    print(one, two)
    """, "What does the print line show?", ["['A', 'B'] ['A', 'B']", "['A', 'B'] []", "[] []"], 1,
    "map and filter return one-pass iterators. list(m) drains it; the second list(m) finds nothing. Wrap it in list() once, or use a list comprehension.",
    {1: "Nothing is computed yet.", 2: "list() pulls every value out. m is now empty.", 3: "Nothing left."}),
  P("partial fixes arguments", "functools.partial is Python's practical currying.",
    """
    from functools import partial
    def power(base, exp):
        return base ** exp
    square = partial(power, exp=2)
    print(square(5))
    """, "What does print(square(5)) show?", ["25", "32", "10"], 0,
    "partial stores the function plus some arguments. square(5) calls power(5, exp=2). The diagram shows the partial object holding an arrow to power and exp = 2.",
    {4: "A partial object: power with exp already filled in."}),
 ]),

dict(id="scope", t="Scope and closures", notes=["Python - Scope and Closures"], new=True,
 blurb="Local, enclosing, global, built-in: how Python decides which variable a name means.",
 pages=[
  P("Assigning makes it local", "Reading a global is fine. Changing one is not.",
    """
    count = 0
    def bump():
        count += 1
    bump()
    """, "What happens when bump() runs?", ["count becomes 1", "UnboundLocalError", "NameError"], 1,
    "Any assignment to a name inside a function makes that name local for the whole function. count += 1 reads the local count before it has a value, so Python raises UnboundLocalError.",
    {3: "count += 1 needs the local count, which has no value yet."}),
  P("global", "Tell Python you mean the module's variable.",
    """
    count = 0
    def bump():
        global count
        count += 1
    bump()
    bump()
    print(count)
    """, "What does print(count) show?", ["0", "1", "2"], 2,
    "global count makes the name refer to the module-level variable, so both calls change it. Use it sparingly: functions that change globals are hard to test.",
    {4: "This changes the global count. Note the function frame has no count of its own."}),
  P("nonlocal and a counter", "A closure that keeps state between calls.",
    """
    def make_counter():
        n = 0
        def inc():
            nonlocal n
            n += 1
            return n
        return inc
    c = make_counter()
    c()
    print(c())
    """, "What does print(c()) show?", ["1", "2", "0"], 1,
    "nonlocal n points inc at the n in make_counter's scope. That variable lives on in inc's closure cell after make_counter returns, so each call adds 1.",
    {2: "n lives in make_counter's frame for now.", 5: "This changes the n in the closure cell, not a new local.",
     8: "make_counter's frame is gone, but inc's closure still holds n."}),
  P("Shadowing a built-in", "list is just a name, and you can tie it to something else.",
    """
    list = [1, 2]
    letters = list("ab")
    """, "What happens on line 2?", ["letters is ['a', 'b']", "TypeError: 'list' object is not callable", "NameError"], 1,
    "Python looks names up Local, Enclosing, Global, then Built-in. The global name list now points at your list, which hides the built-in list type. Avoid naming variables list, dict, str, id or type.",
    {1: "The global name list now hides the built-in list."}),
 ]),

dict(id="arguments", t="Arguments and unpacking", notes=["Python - Arguments and Unpacking"], new=True,
 blurb="Pass by object reference, *args and **kwargs, and star unpacking.",
 pages=[
  P("Functions get the same object", "Does a function get a copy of the list?",
    """
    def add_one(items):
        items.append(1)
    nums = []
    add_one(nums)
    print(nums)
    """, "What does print(nums) show?", ["[]", "[1]", "None"], 1,
    "Arguments are passed by object reference: the parameter is a new name for the same object. Changing that object inside the function changes it for the caller.",
    {2: "items and nums point at the same list, so this changes nums too."}),
  P("Rebinding does not reach the caller", "Same idea, but this time the function assigns.",
    """
    def reset(items):
        items = []
    nums = [5]
    reset(nums)
    print(nums)
    """, "What does print(nums) show?", ["[]", "[5]", "None"], 1,
    "items = [] just moves the local name to a new list. The caller's nums still points at the old one. To empty the caller's list, change the object: items.clear().",
    {2: "Only the local name items moved. nums is untouched."}),
  P("*args and **kwargs", "Collecting extra arguments.",
    """
    def f(a, *args, **kwargs):
        print(a, args, kwargs)
    f(1, 2, 3, x=4)
    """, "What does the print line show?", ["1 (2, 3) {'x': 4}", "1 [2, 3] {'x': 4}", "(1, 2, 3) {'x': 4}"], 0,
    "*args collects extra positional arguments into a tuple. **kwargs collects extra keyword arguments into a dict.",
    {2: "Look at the frame: args is a tuple, kwargs is a dict."}),
  P("Star unpacking", "A star soaks up the rest.",
    """
    first, *rest = [1, 2, 3]
    *init, last = "abc"
    print(rest, init)
    """, "What does the print line show?", ["[2, 3] ['a', 'b']", "(2, 3) ('a', 'b')", "[2, 3] 'ab'"], 0,
    "A starred name in an assignment collects the leftover items into a new list, always a list, even when the source is a string or tuple.",
    {1: "rest is a new list.", 2: "init is a list too, even from a string."}),
 ]),

dict(id="decorators", t="Decorators", notes=["Python - Decorators"],
 blurb="@decorator is f = decorator(f). When that runs, and in what order.",
 pages=[
  P("Decorators run at definition time", "When does the decorator's own code run?",
    """
    def shout(fn):
        print("decorating", fn.__name__)
        return fn
    @shout
    def hi():
        print("hi")
    print("before call")
    hi()
    """, "What are the three printed lines, in order?", ["decorating hi / before call / hi", "before call / decorating hi / hi", "before call / hi / decorating hi"], 0,
    "@shout runs shout(hi) right after the def, at import or definition time, not at call time. That is why decorators can register functions as soon as a module loads.",
    {4: "The def is done, so Python now calls shout(hi)."}, chk="all"),
  P("Stacking order", "Two decorators on one function.",
    """
    def a(fn):
        def w():
            print("a")
            return fn()
        return w
    def b(fn):
        def w():
            print("b")
            return fn()
        return w
    @a
    @b
    def f():
        print("f")
    f()
    """, "What does f() print, in order?", ["a / b / f", "b / a / f", "f / b / a"], 0,
    "Decorators are applied bottom-up, so f = a(b(f)). At call time the outermost wrapper runs first: a's wrapper, then b's, then f itself.",
    {}, chk="all"),
  P("Without functools.wraps", "What is the decorated function called now?",
    """
    def deco(fn):
        def wrapper(*args):
            return fn(*args)
        return wrapper
    @deco
    def greet():
        pass
    print(greet.__name__)
    """, "What does the print line show?", ["greet", "wrapper", "deco"], 1,
    "The name greet now points at wrapper, so its __name__, docstring and signature are wrapper's. Put @functools.wraps(fn) on the wrapper to copy greet's identity across.",
    {}),
  P("A counting decorator", "A wrapper can keep state on itself.",
    """
    def count(fn):
        def w(*args):
            w.calls += 1
            return fn(*args)
        w.calls = 0
        return w
    @count
    def sq(x):
        return x * x
    sq(2)
    sq(3)
    print(sq.calls)
    """, "What does print(sq.calls) show?", ["0", "1", "2"], 2,
    "Functions are objects, so they can carry attributes. The counter lives on the wrapper, and sq now points at the wrapper.",
    {5: "The wrapper gets a calls attribute, starting at 0."}),
 ]),

dict(id="recursion", t="Recursion and memoization", notes=["Python - Recursion", "Python - Memoization"],
 blurb="Watch the call stack grow and shrink, then see a cache cut the work.",
 pages=[
  P("The call stack", "Each recursive call gets its own frame with its own n.",
    """
    def fact(n):
        if n <= 1:
            return 1
        return n * fact(n - 1)
    print(fact(3))
    """, "At the deepest point, how many fact frames are on the stack?", ["1", "3", "4"], 1,
    "fact(3) calls fact(2), which calls fact(1). Three frames are stacked, each with its own n, until fact(1) hits the base case and the results multiply back up: 1, 2, 6.",
    {2: "Base case check.", 4: "This frame waits here while it calls fact(n - 1)."}, chk="none"),
  P("A cache cuts the work", "How many times does the body run with lru_cache?",
    """
    from functools import lru_cache
    calls = []
    @lru_cache(maxsize=None)
    def fib(n):
        calls.append(n)
        return n if n < 2 else fib(n - 1) + fib(n - 2)
    fib(5)
    print(len(calls))
    """, "What does print(len(calls)) show?", ["6", "15", "5"], 0,
    "With the cache, each n from 0 to 5 is computed once: 6 runs. Without it, plain recursive fib(5) runs the body 15 times, and the gap grows exponentially. Watch the cache's hits and misses in the diagram.",
    {5: "The body runs only on a cache miss."}),
 ]),

dict(id="stacks", t="Stacks and queues", notes=["Python - Stacks", "Python - Queues"],
 blurb="LIFO with a list, FIFO with a deque, priority with heapq.",
 pages=[
  P("A list as a stack", "Last in, first out.",
    """
    stack = []
    stack.append(1)
    stack.append(2)
    stack.append(3)
    stack.pop()
    print(stack.pop())
    """, "What does print(stack.pop()) show?", ["1", "2", "3"], 1,
    "append pushes onto the end and pop() takes from the end. 3 came off first, so the next pop gives 2.",
    {5: "3 is popped and thrown away."}),
  P("A deque as a queue", "appendleft adds to the front.",
    """
    from collections import deque
    q = deque()
    q.append("a")
    q.append("b")
    q.appendleft("c")
    print(q.popleft())
    """, "What does print(q.popleft()) show?", ["a", "b", "c"], 2,
    "deque has O(1) adds and removes at both ends. appendleft put c at the front, so popleft returns it. Never use list.pop(0) as a queue: it is O(n).",
    {5: "c goes in at the front."}),
  P("heapq pops the smallest", "A priority queue of (priority, task) tuples.",
    """
    import heapq
    pq = []
    heapq.heappush(pq, (2, "write"))
    heapq.heappush(pq, (1, "read"))
    heapq.heappush(pq, (3, "sleep"))
    print(heapq.heappop(pq)[1])
    """, "What does the print line show?", ["write", "read", "sleep"], 1,
    "heapq is a min-heap: heappop always returns the smallest item, and tuples compare by their first element. Notice the list is not fully sorted, only heap-ordered.",
    {4: "(1, 'read') moves to the front of the heap."}),
  P("Matching brackets", "The classic stack problem.",
    """
    def balanced(s):
        pairs = {")": "(", "]": "["}
        stack = []
        for ch in s:
            if ch in "([":
                stack.append(ch)
            elif stack.pop() != pairs[ch]:
                return False
        return not stack
    print(balanced("([)]"))
    """, "What does the print line show?", ["True", "False", "IndexError"], 1,
    "Each closer must match the most recent opener. After ( and [, the ) is checked against the top of the stack, [, and fails. Counting brackets alone would wrongly say this is balanced.",
    {6: "Push the opener.", 7: "Pop the most recent opener and compare."}),
 ]),

dict(id="linked", t="Linked lists", notes=["Python - Linked Lists"],
 blurb="Nodes and next pointers, built and walked one arrow at a time.",
 pages=[
  P("Prepending reverses", "Each new node becomes the head.",
    """
    class Node:
        def __init__(self, value, next=None):
            self.value = value
            self.next = next
    head = None
    for v in [1, 2, 3]:
        head = Node(v, head)
    print(head.value)
    """, "What does print(head.value) show?", ["1", "3", "None"], 1,
    "Prepending is O(1): the new node points at the old head, then head moves to the new node. The last value added ends up at the front.",
    {7: "A new node points at the old head, then head moves to it."}),
  P("Walking the list", "Follow next until it runs out.",
    """
    class Node:
        def __init__(self, value, next=None):
            self.value = value
            self.next = next
    head = Node(1, Node(2))
    node = head
    while node:
        node = node.next
    print(node)
    """, "What does print(node) show after the loop?", ["None", "the last Node", "the first Node"], 0,
    "The loop stops when node becomes None, so after a traversal the walker points at nothing. Keep a separate head name, or you lose the list.",
    {8: "Move the walker one arrow along."}),
  P("Losing a node", "Move head and see what happens to the first node.",
    """
    class Node:
        def __init__(self, value, next=None):
            self.value = value
            self.next = next
    head = Node(1, Node(2))
    head = head.next
    print(head.value)
    """, "What does print(head.value) show?", ["1", "2", "None"], 1,
    "head now points at the second node. Nothing points at node 1 any more, so it vanishes from the diagram: Python frees it. That is how deleting from the front works.",
    {6: "Nothing points at the first node now, so it is gone."}),
 ]),

dict(id="trees", t="Binary search trees", notes=["Python - Binary Trees"],
 blurb="Smaller goes left, larger goes right, and why sorted input ruins it.",
 pages=[
  P("Building a BST", "Insert 2, then 1, then 3.",
    """
    class T:
        def __init__(self, v):
            self.v, self.left, self.right = v, None, None
    def insert(node, v):
        if node is None:
            return T(v)
        if v < node.v:
            node.left = insert(node.left, v)
        else:
            node.right = insert(node.right, v)
        return node
    root = None
    for v in [2, 1, 3]:
        root = insert(root, v)
    print(root.left.v, root.right.v)
    """, "What does the print line show?", ["1 3", "3 1", "2 3"], 0,
    "The first value becomes the root. Smaller values go left and larger go right. With 2 at the root, the tree is balanced: depth 2 for 3 nodes.",
    {6: "Empty spot found: make a new node here."}),
  P("Sorted input", "Same code, but insert 1, 2, 3 in order.",
    """
    class T:
        def __init__(self, v):
            self.v, self.left, self.right = v, None, None
    def insert(node, v):
        if node is None:
            return T(v)
        if v < node.v:
            node.left = insert(node.left, v)
        else:
            node.right = insert(node.right, v)
        return node
    root = None
    for v in [1, 2, 3]:
        root = insert(root, v)
    print(root.left, root.right.right.v)
    """, "What does the print line show?", ["None 3", "1 3", "AttributeError"], 0,
    "Sorted input sends every value right, so the tree becomes a chain: a linked list in disguise. Search drops from O(log n) to O(n). Self-balancing trees, like red-black trees, fix this.",
    {}),
 ]),

dict(id="redblack", t="Red-black trees", notes=["Python - Red-Black Trees"],
 blurb="How a BST keeps itself balanced: rotations, colour rules, and the two insert fixes.",
 pages=[
  P("A left rotation", "A rotation is three pointer moves. Here it turns a chain 1, 2, 3 into a balanced tree.",
    """
    class N:
        def __init__(self, v, color, left=None, right=None):
            self.v, self.color, self.left, self.right = v, color, left, right
    def rotate_left(x):
        y = x.right
        x.right = y.left
        y.left = x
        return y
    root = N(1, "B", right=N(2, "R", right=N(3, "R")))
    root = rotate_left(root)
    print(root.v, root.left.v, root.right.v)
    """, "What does the print show?", ["1 2 3", "2 1 3", "3 2 1"], 1,
    "rotate_left lifts x's right child y into x's place and makes x its left child. Only a few pointers change, so a rotation is O(1) no matter how big the tree is, and the in-order sequence (1, 2, 3) stays the same, so it's still a valid BST.",
    {5: "y is the node that will move up.", 6: "x takes over y's left subtree. Here it's empty.", 7: "x hangs under y now.", 9: "Root at 1, a chain going right."}),
  P("Who keeps the middle subtree?", "The same rotation, but now the node that moves up has a left child (1.5).",
    """
    class N:
        def __init__(self, v, color, left=None, right=None):
            self.v, self.color, self.left, self.right = v, color, left, right
    def rotate_left(x):
        y = x.right
        x.right = y.left
        y.left = x
        return y
    root = N(1, "B", right=N(2, "R", left=N(1.5, "B"), right=N(3, "B")))
    root = rotate_left(root)
    print(root.left.right.v)
    """, "1.5 sits between 1 and 2. After the rotation, what does print(root.left.right.v) show?", ["1.5", "AttributeError", "3"], 0,
    "1.5 is bigger than 1 and smaller than 2. Once 2 moves up, the only place between them is 1's right side, which is what x.right = y.left does. That line is the one people forget, and forgetting it silently drops a whole subtree.",
    {6: "x.right now points at 1.5: the middle subtree changes parent.", 7: "2 lets go of 1.5 and takes 1 as its left child."}),
  P("Counting black nodes", "Rule 5: every path down to an empty (NIL) spot passes the same number of black nodes. NIL counts as black.",
    """
    class N:
        def __init__(self, v, color, left=None, right=None):
            self.v, self.color, self.left, self.right = v, color, left, right
    def black_counts(node, seen=0, out=None):
        out = set() if out is None else out
        if node is None:
            out.add(seen + 1)
            return out
        seen += node.color == "B"
        black_counts(node.left, seen, out)
        black_counts(node.right, seen, out)
        return out
    root = N(2, "B", left=N(1, "R"), right=N(3, "B"))
    print(sorted(black_counts(root)))
    """, "What does the print show?", ["[2]", "[2, 3]", "[3]"], 1,
    "Paths through red 1 pass two blacks (2 and NIL), and paths through black 3 pass three (2, 3 and NIL). Two different counts means the tree breaks rule 5. Colouring 3 red would make every path count 2. Equal black counts are what guarantee the longest path is at most twice the shortest.",
    {9: "True counts as 1, so this adds 1 only for black nodes.", 7: "Reached an empty spot: record this path's count, plus 1 for the black NIL."}),
  P("Insert fix 1: red uncle", "Inserting 4 (new nodes are red) under red 3 breaks rule 4: two reds in a row. The uncle, 1, is red too.",
    """
    class N:
        def __init__(self, v, color, left=None, right=None):
            self.v, self.color, self.left, self.right = v, color, left, right
    g = N(2, "B", left=N(1, "R"), right=N(3, "R"))
    parent, uncle = g.right, g.left
    parent.right = N(4, "R")
    if uncle.color == "R":
        parent.color = uncle.color = "B"
        g.color = "R"
    g.color = "B"
    print(g.color, parent.color, parent.right.color)
    """, "What does the print show?", ["B B R", "R B R", "B R R"], 0,
    "With a red uncle the fix is only recolouring: the parent and uncle become black and the grandparent red, which moves the problem two levels up. The grandparent is the root here, and the root is always black, so the last step recolours it. No rotation was needed.",
    {6: "Red 4 under red 3: rule 4 is broken.", 8: "Parent and uncle turn black.", 9: "Grandparent turns red, which pushes the problem up.", 10: "The root must be black (rule 2)."}),
  P("Insert fix 2: black uncle", "Inserting 3 into the chain 1, 2 gives two reds in a row, and the uncle is an empty spot, which counts as black.",
    """
    class N:
        def __init__(self, v, color, left=None, right=None):
            self.v, self.color, self.left, self.right = v, color, left, right
    def rotate_left(x):
        y = x.right
        x.right = y.left
        y.left = x
        return y
    root = N(1, "B", right=N(2, "R", right=N(3, "R")))
    root = rotate_left(root)
    root.color, root.left.color = "B", "R"
    print(root.v, root.color, root.left.color, root.right.color)
    """, "What does the print show?", ["2 B R R", "2 R B B", "1 B R R"], 0,
    "A black uncle means recolouring alone can't fix it, so rotate at the grandparent and swap the colours of the old grandparent and parent. 2 becomes a black root with two red children: no red-red pair, and every path has the same black count. This case always ends the fix-up.",
    {9: "Red 3 under red 2. The uncle (1's left) is NIL, which counts as black.", 10: "Rotate at the grandparent, 1.", 11: "Swap colours: 2 becomes black, 1 red."}),
  P("Why bother: worst-case height", "Comparing worst-case heights for 1,000 inserts.",
    """
    import math
    n = 1000
    plain_bst = n
    red_black = int(2 * math.log2(n + 1))
    print(plain_bst, red_black)
    """, "What does the print show?", ["1000 19", "1000 1000", "10 10"], 0,
    "Sorted input turns a plain BST into a chain n nodes tall, so every lookup is O(n). A red-black tree's height is at most 2·log2(n+1), so 1,000 nodes need at most 19 steps, and a million need at most 39. That guarantee is why C++ std::map and Java's TreeMap use one.",
    {3: "Sorted inserts into a plain BST make a chain: height n.", 4: "The red-black height limit."}),
  P("In Python: a sorted list", "Python has no built-in balanced tree. bisect keeps a plain list sorted.",
    """
    import bisect
    scores = []
    for s in (50, 10, 30):
        bisect.insort(scores, s)
    print(scores, bisect.bisect_left(scores, 30))
    """, "What does the print show?", ["[50, 10, 30] 2", "[10, 30, 50] 1", "[10, 30, 50] 2"], 1,
    "insort finds the slot with a binary search and inserts there, so the list stays sorted. bisect_left returns the index where 30 sits. The search is O(log n), but inserting into a list shifts items, which is O(n). For many inserts plus range queries, use sortedcontainers' SortedList or SortedDict rather than writing a red-black tree yourself.",
    {4: ["Into the empty list.", "10 goes before 50.", "30 goes between them."]}),
 ]),

dict(id="pnp", t="P vs NP, hands on", notes=["Python - P vs NP"],
 blurb="Checking an answer versus finding one: brute-force search, exponential growth, and when greedy shortcuts fail.",
 pages=[
  P("Checking is quick", "Subset sum: is there a group of numbers that adds up to the target? Someone hands you a candidate answer.",
    """
    nums = [3, 34, 4, 12, 5, 2]
    target = 9
    candidate = [4, 5]
    ok = all(x in nums for x in candidate) and sum(candidate) == target
    print(ok)
    """, "What does print(ok) show?", ["True", "False", "None"], 0,
    "Checking a proposed answer is one pass over it: are these numbers in the list, and do they add up? That takes polynomial time, which puts subset sum in NP. The hard part is finding the candidate in the first place.",
    {3: "The certificate: a proposed answer to check.", 4: "One pass to check it. No searching."}),
  P("Finding means searching", "No candidate this time. Try every group, smallest groups first, until one works.",
    """
    from itertools import combinations
    nums = [3, 34, 4, 12, 5, 2]
    target = 9
    tries = 0
    def search():
        global tries
        for size in range(1, len(nums) + 1):
            for combo in combinations(nums, size):
                tries += 1
                if sum(combo) == target:
                    return combo
    print(search(), tries)
    """, "What does the print show?", ["(4, 5) 2", "(4, 5) 17", "(3, 4, 2) 17"], 1,
    "6 single numbers fail, then pairs are tried in order until (4, 5) is the 11th pair: 17 tries in total. Brute force can try up to every subset, and no known algorithm for subset sum avoids that kind of blow-up in the worst case. That gap between checking and finding is the whole P vs NP question.",
    {9: "Watch tries count up in the global frame.", 10: "Checking each candidate is cheap. There are just a lot of them."}),
  P("One more item doubles the work", "Counting every possible group of items, including the empty one.",
    """
    from itertools import combinations
    def count_subsets(items):
        return sum(1 for k in range(len(items) + 1) for _ in combinations(items, k))
    print(count_subsets("abc"), count_subsets("abcd"))
    """, "What does the print show?", ["6 10", "7 15", "8 16"], 2,
    "Each item is either in or out, so n items give 2**n subsets, and each extra item doubles the count. 30 items is about a billion subsets, and 60 items is about a billion billion. That's exponential growth, O(2**n).",
    {4: "Count for 3 items, then 4."}),
  P("Polynomial vs exponential", "n = 50. A cubic algorithm against an exponential one, at a billion steps a second.",
    """
    n = 50
    cubic_seconds = n ** 3 / 1e9
    exp_days = round(2 ** n / 1e9 / 86400)
    print(cubic_seconds, exp_days)
    """, "What does the print show?", ["0.000125 13", "0.125 13", "0.000125 0"], 0,
    "n**3 is 125,000 steps, done in a fraction of a millisecond. 2**50 steps take about 13 days, and n = 60 would take about 36 years. That's why 'efficient' means polynomial: polynomial growth stays usable as inputs grow, and exponential growth doesn't.",
    {2: "125,000 steps.", 3: "About a quadrillion steps, converted to days."}),
  P("Greedy is fast but not optimal", "Knapsack: take the most value that fits in a weight limit of 50. The greedy rule: best value per kilo first.",
    """
    items = [("A", 60, 10), ("B", 100, 20), ("C", 120, 30)]
    cap = 50
    picked, room = [], cap
    for name, value, weight in sorted(items, key=lambda i: i[1] / i[2], reverse=True):
        if weight <= room:
            picked.append(name)
            room -= weight
    print(picked, sum(v for n, v, w in items if n in picked))
    """, "What does greedy pick, and for how much?", ["['A', 'B'] 160", "['B', 'C'] 220", "['A', 'B', 'C'] 280"], 0,
    "Greedy takes A (6 per kilo), then B (5), and then C no longer fits, for a total of 160. The best answer is B + C = 220. Knapsack is NP-complete, so in practice you use a heuristic like this (fast, not always optimal), an approximation algorithm, or an exact solver such as OR-Tools, which is exponential in the worst case but often fast on real inputs.",
    {4: "Sorted by value per kilo: A, then B, then C.", 5: ["A fits.", "B fits.", "C weighs 30 and only 20 is left."]}),
  P("Multiply fast, factor slowly", "The asymmetry behind RSA: making the number is one multiplication; undoing it means searching.",
    """
    n = 11 * 13
    d = 2
    tries = 0
    while n % d:
        tries += 1
        d += 1
    print(d, tries)
    """, "What does print(d, tries) show?", ["11 9", "13 11", "143 141"], 0,
    "Making 143 took one multiplication. Finding a factor by trial division took 9 tries, and the work grows with the size of the factors. For the 300-digit numbers used in RSA, no known method finishes in any practical time. One caveat: factoring isn't known to be NP-complete.",
    {1: "One step to make the number.", 4: "Keeps going while d doesn't divide n evenly."}),
  P("Checking a colouring", "Graph colouring: neighbours must have different colours. Here's a proposed 2-colouring of a triangle.",
    """
    edges = [("A", "B"), ("B", "C"), ("C", "A")]
    colors = {"A": "red", "B": "blue", "C": "red"}
    valid = all(colors[a] != colors[b] for a, b in edges)
    print(valid)
    """, "What does print(valid) show?", ["True", "False", "KeyError"], 1,
    "The edge C-A joins two red nodes, so this colouring fails, and checking it took one pass over the edges. In fact no 2-colouring of a triangle exists. 2-colouring is easy in general (it's in P), but 3-colouring is NP-complete: quick to check, with no known quick way to find.",
    {3: "One pass over the edges: that's the whole check."}),
 ]),

dict(id="hashmaps", t="Hash tables", notes=["Python - Hashmaps"],
 blurb="Buckets, collisions, and what can be a key.",
 pages=[
  P("A tiny hash table", "A toy hash: add up the letter codes, mod 4.",
    """
    buckets = [[], [], [], []]
    def h(key):
        return sum(map(ord, key)) % 4
    for k in ["ab", "ba", "d"]:
        buckets[h(k)].append(k)
    print(buckets)
    """, "What does print(buckets) show?", ["[['d'], [], [], ['ab', 'ba']]", "[['ab'], ['ba'], ['d'], []]", "[['d'], ['ab'], ['ba'], []]"], 0,
    "'ab' and 'ba' have the same letters, so this naive hash gives them the same bucket: a collision. Chaining stores both in a list. Real hashes mix the bits much better, so collisions are rare.",
    {5: ["'ab': 97 + 98 = 195, and 195 % 4 = 3.", "'ba': same letters, same bucket. Collision.", "'d': 100 % 4 = 0."]}),
  P("Keys must be hashable", "Can a list be a dict key?",
    """
    d = {}
    key = [1, 2]
    d[key] = "x"
    """, "What happens on line 3?", ["d is {[1, 2]: 'x'}", "TypeError: unhashable type: 'list'", "KeyError"], 1,
    "A mutable list could change after it is stored, which would break its bucket, so lists are unhashable. Use a tuple: d[(1, 2)] = 'x'.",
    {}),
  P("in checks keys", "Membership tests on a dict.",
    """
    d = {"a": 1}
    print("a" in d, 1 in d)
    """, "What does the print line show?", ["True True", "True False", "False True"], 1,
    "in on a dict checks keys only, in O(1) on average. To search values use 1 in d.values(), which is O(n).",
    {}),
  P("Counter", "A dict subclass for counting.",
    """
    from collections import Counter
    c = Counter("banana")
    print(c.most_common(1))
    """, "What does the print line show?", ["[('a', 3)]", "[('b', 1)]", "{'a': 3}"], 0,
    "Counter maps each item to how many times it appears. most_common(n) returns the top n as (item, count) pairs.",
    {}),
 ]),

dict(id="tries", t="Tries", notes=["Python - Tries"],
 blurb="A tree of nested dicts where shared prefixes share a path.",
 pages=[
  P("Building a trie", "Two words that share 'ca'.",
    """
    root = {}
    for w in ["car", "cat"]:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node["$"] = True
    print(list(root["c"]["a"]))
    """, "What does the print line show?", ["['r', 't']", "['car', 'cat']", "['a']"], 0,
    "Both words walk the same c, a path, then split into r and t. '$' marks the end of a word. setdefault creates the child dict only if it is missing.",
    {5: "Step down one letter, creating the dict if needed.", 6: "Mark the end of a word."}),
  P("Word or prefix?", "'ca' is a prefix, but is it a word?",
    """
    root = {"c": {"a": {"t": {"$": True}}}}
    def walk(word):
        node = root
        for ch in word:
            if ch not in node:
                return None
            node = node[ch]
        return node
    print("$" in walk("ca"), walk("ca") is not None)
    """, "What does the print line show?", ["True True", "False True", "False False"], 1,
    "The walk for 'ca' succeeds, so it is a prefix. But that node has no '$' end marker, so 'ca' is not a stored word.",
    {}),
 ]),

dict(id="graphs", t="Graphs, BFS and DFS", notes=["Python - Graphs", "Python - BFS and DFS"],
 blurb="The same graph, two traversal orders.",
 pages=[
  P("Breadth-first", "A queue visits level by level.",
    """
    from collections import deque
    graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
    seen, q, order = {"A"}, deque(["A"]), []
    while q:
        node = q.popleft()
        order.append(node)
        for nbr in graph[node]:
            if nbr not in seen:
                seen.add(nbr)
                q.append(nbr)
    print(order)
    """, "What does print(order) show?", ["['A', 'B', 'C', 'D']", "['A', 'B', 'D', 'C']", "['A', 'C', 'D', 'B']"], 0,
    "BFS takes nodes from the front of a queue, so it finishes each level before the next. D is seen from B first and queued once, thanks to seen.",
    {5: "Take the oldest node from the front.", 9: "Mark it seen when queued, so D is never queued twice."}),
  P("Depth-first with a stack", "Same graph, a stack instead of a queue.",
    """
    graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
    seen, stack, order = set(), ["A"], []
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        order.append(node)
        stack.extend(graph[node])
    print(order)
    """, "What does print(order) show?", ["['A', 'B', 'D', 'C']", "['A', 'C', 'D', 'B']", "['A', 'B', 'C', 'D']"], 1,
    "The stack pops the last neighbour pushed, so DFS dives into C before B: neighbours come out in reverse. Push reversed(graph[node]) if you want the left-to-right order a recursive DFS gives.",
    {4: "Take the newest node from the end.", 9: "Push all neighbours. The last one is explored first."}),
 ]),

dict(id="classes", t="Classes and instances", notes=["Python - Classes"],
 blurb="Class attributes, instance attributes, equality and inheritance.",
 pages=[
  P("A shared class attribute", "A list defined in the class body.",
    """
    class Bag:
        items = []
        def add(self, x):
            self.items.append(x)
    a = Bag()
    b = Bag()
    a.add(1)
    print(b.items)
    """, "What does print(b.items) show?", ["[]", "[1]", "AttributeError"], 1,
    "items lives on the class, not on each instance, so every Bag shares one list. Create mutable attributes in __init__ (self.items = []) or use a dataclass field(default_factory=list).",
    {5: "The instance has no attributes of its own. items lives on the class."}),
  P("Assignment shadows", "Setting an attribute on one instance.",
    """
    class Account:
        bank = "First"
    a = Account()
    b = Account()
    a.bank = "Second"
    print(b.bank, Account.bank)
    """, "What does the print line show?", ["First First", "Second Second", "Second First"], 0,
    "a.bank = ... creates an instance attribute on a only, which hides the class attribute for a. b and the class still see 'First'. Compare with the last page: mutating changes the shared object, assigning does not.",
    {5: "a now has its own bank. The class attribute is unchanged."}),
  P("__eq__ without __hash__", "Can these objects go in a set?",
    """
    class P:
        def __init__(self, x):
            self.x = x
        def __eq__(self, other):
            return self.x == other.x
    same = P(1) == P(1)
    s = {P(1)}
    """, "What happens on line 7?", ["s holds one P", "TypeError: unhashable type: 'P'", "same is False"], 1,
    "Defining __eq__ sets __hash__ to None, because equal objects must hash equal and Python can't guess how. Define __hash__ too, or use @dataclass(frozen=True).",
    {6: "== uses your __eq__: True."}),
  P("Dataclass equality", "@dataclass writes __eq__ for you.",
    """
    from dataclasses import dataclass
    @dataclass
    class Pt:
        x: int
        y: int
    a, b = Pt(1, 2), Pt(1, 2)
    print(a == b, a is b)
    """, "What does the print line show?", ["True False", "True True", "False False"], 0,
    "The generated __eq__ compares fields, so a == b. They are still two separate objects, so a is b is False.",
    {}),
  P("Forgetting super().__init__", "A subclass with its own __init__.",
    """
    class A:
        def __init__(self):
            self.x = 1
    class B(A):
        def __init__(self):
            self.y = 2
    b = B()
    print(hasattr(b, "x"))
    """, "What does the print line show?", ["True", "False", "AttributeError"], 1,
    "B's __init__ replaces A's. Unless it calls super().__init__(), A's setup never runs, so b has y but no x.",
    {6: "Only y is set. A.__init__ never runs."}),
 ]),

dict(id="types", t="Object types and their methods", notes=["Python - Object Types and Methods"], new=True,
 blurb="Every value is an object with a type, and its methods live on that type. How methods bind, how operators call them, and how to add your own.",
 pages=[
  P("Every value has a type", "bool is a kind of int. Watch what isinstance says.",
    """
    kinds = [type(x).__name__ for x in (3, 2.5, "hi", [1], None)]
    print(kinds)
    print(isinstance(True, int), True + True)
    """, "What does the last print line show?", ["False 2", "True 2", "True TrueTrue"], 1,
    "type(x) gives the class of any value, even 3 and None. bool is a subclass of int, so True is an int equal to 1, and True + True is 2. isinstance checks the whole family tree; type(x) is int checks one exact class.",
    {1: "Every value is an object, and type() tells you its class.", 3: "bool inherits from int, so isinstance says yes."}, chk="last"),
  P("A method is a function on the class", "Two ways to call the same method.",
    """
    s = "hi"
    up = s.upper
    print(str.upper(s), up())
    """, "What does the print line show?", ["HI HI", "hi HI", "TypeError: upper() missing an argument"], 0,
    "Methods are functions stored on the class. s.upper looks up str.upper and binds s to it as self, giving a bound method you can keep and call later. str.upper(s) passes self by hand. Go's method values and C's push(&s, 1) are the same idea.",
    {2: "up is a bound method: str.upper with s already filled in as self."}),
  P("Some methods change, some return", "list methods and str methods behave differently.",
    """
    nums = [3, 1, 2]
    word = "go"
    r1 = nums.sort()
    r2 = word.upper()
    print(nums, r1, word, r2)
    """, "What does the print line show?", ["[1, 2, 3] None go GO", "[3, 1, 2] [1, 2, 3] GO GO", "[1, 2, 3] None GO GO"], 0,
    "Methods of mutable types (list, dict, set) usually change the object in place and return None. Methods of immutable types (str, int, tuple) can't change the object, so they return a new one. If a method returns None, it probably changed something.",
    {3: "sort changes the list in place and returns None.", 4: "Strings can't change: upper returns a new string."}),
  P("Operators call dunder methods", "a + b calls a.__add__(b).",
    """
    class Vec:
        def __init__(self, x, y):
            self.x, self.y = x, y
        def __add__(self, other):
            return Vec(self.x + other.x, self.y + other.y)
        def __repr__(self):
            return f"Vec({self.x}, {self.y})"
    v = Vec(1, 2) + Vec(3, 4)
    print(v)
    """, "What does print(v) show?", ["Vec(4, 6)", "<__main__.Vec object at 0x...>", "TypeError: unsupported operand"], 0,
    "Python turns operators into method calls: + calls __add__, == calls __eq__, len() calls __len__, print calls __str__ (or __repr__ if there is no __str__). Defining them makes your type work with the built-in syntax. Go has no operator overloading; it uses named methods such as String() instead.",
    {8: "+ becomes Vec(1, 2).__add__(Vec(3, 4))."}),
  P("__len__ decides truthiness", "An object with no __bool__ is false when its length is 0.",
    """
    class Queue:
        def __init__(self):
            self.items = []
        def __len__(self):
            return len(self.items)
    q = Queue()
    print("empty" if not q else "has items")
    """, "What does the print line show?", ["empty", "has items", "TypeError"], 0,
    "if q asks q.__bool__(); with no __bool__, Python uses __len__ and treats 0 as false. That is why empty lists, strings and dicts are false. Without either method, every object is true.",
    {7: "not q calls len(q), which is 0, so q counts as false."}),
  P("Subclass a built-in type", "Add a method to str by subclassing it. Then use +.",
    """
    class Shout(str):
        def loud(self):
            return self.upper() + "!"
    s = Shout("hi")
    t = s + " there"
    print(s.loud(), type(t).__name__)
    """, "What does the print line show?", ["HI! Shout", "HI! str", "AttributeError: 'str' object has no attribute 'loud'"], 1,
    "You can't add methods to str itself, but a subclass can. The catch: str's own methods and operators return plain str, so t has lost the loud method. Go handles this with a named type (type Shout string), and C with plain functions.",
    {4: "s is a Shout: a str with one extra method.", 5: "str.__add__ returns a plain str, not a Shout."}),
  P("classmethod builds objects", "An alternative constructor that parses text.",
    """
    class Date:
        def __init__(self, y, m, d):
            self.y, self.m, self.d = y, m, d
        @classmethod
        def parse(cls, text):
            y, m, d = map(int, text.split("-"))
            return cls(y, m, d)
    d = Date.parse("2024-02-29")
    print(d.m, type(d).__name__)
    """, "What does the print line show?", ["2 Date", "02 Date", "2 str"], 0,
    "A classmethod gets the class as its first argument (cls) instead of an instance. It is the usual way to offer extra constructors, like dict.fromkeys or datetime.fromisoformat. Because it uses cls, a subclass calling parse gets a subclass object.",
    {5: "cls is the Date class itself.", 7: "cls(y, m, d) calls Date(...)."}),
  P("@property looks like a field", "area is a method, used without brackets.",
    """
    class Square:
        def __init__(self, side):
            self.side = side
        @property
        def area(self):
            return self.side ** 2
    sq = Square(3)
    sq.side = 4
    print(sq.area)
    """, "What does print(sq.area) show?", ["9", "16", "<bound method Square.area>"], 1,
    "@property runs the method each time the attribute is read, so area is always up to date with side. It lets a class start with a plain attribute and switch to a computed one later without changing callers. Go and C have no properties: you call a method or function.",
    {8: "side changes. area is not stored, so nothing else needs updating.", 6: "Runs on each read of sq.area: 4 ** 2."}),
  P("Duck typing", "total works with anything that has the right method.",
    """
    class Wallet:
        def __init__(self, cash):
            self.cash = cash
        def value(self):
            return self.cash
    class Stock:
        def value(self):
            return 40
    def total(things):
        return sum(t.value() for t in things)
    print(total([Wallet(10), Stock()]))
    """, "What does the print line show?", ["50", "TypeError: Stock is not a Wallet", "10"], 0,
    "Python never checks types before a call: if it has a value() method, it works ('if it quacks like a duck'). Go's interfaces are the compile-time version of this: any type with the right methods fits, without declaring it. typing.Protocol lets a type checker see the same rule.",
    {11: "total calls value() on each item, whatever its class."}),
 ]),

dict(id="enums", t="Enums", notes=["Python - Enums"],
 blurb="Named constants, lookups by value, and the aliasing trap.",
 pages=[
  P("Enum is not its value", "Comparing a member to a plain string.",
    """
    from enum import Enum
    class Status(Enum):
        ACTIVE = "active"
    print(Status.ACTIVE == "active", Status("active") is Status.ACTIVE)
    """, "What does the print line show?", ["True True", "False True", "False False"], 1,
    "A plain Enum member never equals its raw value. Status('active') looks a member up by value, and members are singletons, so is works.",
    {}),
  P("Duplicate values alias", "Two names, one value.",
    """
    from enum import Enum
    class Color(Enum):
        RED = 1
        CRIMSON = 1
    print(Color.CRIMSON is Color.RED, len(list(Color)))
    """, "What does the print line show?", ["False 2", "True 1", "True 2"], 1,
    "A repeated value makes the second name an alias of the first member. Iteration skips aliases. Add @unique to make this an error.",
    {}),
  P("StrEnum acts like a string", "Python 3.11 and later.",
    """
    from enum import StrEnum
    class Mode(StrEnum):
        READ = "read"
    print(Mode.READ == "read", f"{Mode.READ}")
    """, "What does the print line show?", ["True read", "False Mode.READ", "True Mode.READ"], 0,
    "StrEnum members are real str objects, so they compare equal to strings and format as their value. Handy for JSON and config, at the cost of some type safety.",
    {}),
 ]),

dict(id="errors", t="Errors and cleanup", notes=["Python - Error Handling"],
 blurb="try, except, else, finally: which block runs, and when.",
 pages=[
  P("finally beats return", "A return inside try.",
    """
    def f():
        try:
            return "try"
        finally:
            print("finally")
    print(f())
    """, "What is printed, in order?", ["try / finally", "finally / try", "finally"], 1,
    "finally runs before the function actually returns, even after a return statement. The return value is held, finally prints, then the caller prints the value.",
    {5: "The return value is waiting, but finally runs first."}, chk="all"),
  P("Order of except clauses", "The first match wins.",
    """
    try:
        int("x")
    except Exception:
        print("general")
    except ValueError:
        print("value")
    """, "What does it print?", ["general", "value", "general / value"], 0,
    "Python checks except clauses top to bottom. ValueError is a subclass of Exception, so the general clause catches it and the specific one never runs. Put specific exceptions first.",
    {2: "int('x') raises ValueError."}),
  P("else and finally", "The happy path.",
    """
    try:
        n = int("5")
    except ValueError:
        print("bad")
    else:
        print("ok", n)
    finally:
        print("done")
    """, "What is printed, in order?", ["ok 5 / done", "done / ok 5", "bad / done"], 0,
    "else runs only if the try block raised nothing. finally always runs last. Keeping code in else, not in try, makes it clear which line you expected to fail.",
    {}, chk="all"),
  P("Chaining with from", "Translate an error but keep the cause.",
    """
    try:
        try:
            {}["k"]
        except KeyError as e:
            raise ValueError("bad config") from e
    except ValueError as err:
        print(type(err.__cause__).__name__)
    """, "What does the print line show?", ["KeyError", "ValueError", "NoneType"], 0,
    "raise ... from e stores the original exception in __cause__, so the traceback shows both: what broke, and how you described it.",
    {}),
 ]),

dict(id="files", t="File handling", notes=["Python - File Handling"],
 blurb="Opening, reading and writing real files: with blocks, modes, CSV, JSON and pathlib.",
 pages=[
  P("with closes the file", "The file object outlives the with block. Is it still usable?",
    """
    with open("notes.txt", "w", encoding="utf-8") as f:
        f.write("hi\\n")
    print(f.closed)
    """, "What does print(f.closed) show?", ["True", "False", "NameError: f is gone"], 0,
    "with does not delete the name f: it only guarantees f.close() runs when the block ends, even if an error is raised inside it. The object still exists, closed, so any further read or write raises ValueError.",
    {1: "open() returns a file object, and f points at it. Its state is open.", 2: "write() returns the number of characters written, but nothing here uses it.",
     3: "The block has ended, so the file was closed. f still points at it."}),
  P("w wipes, a appends", "Three writes to the same file with different modes.",
    """
    with open("log.txt", "w", encoding="utf-8") as f:
        f.write("one\\n")
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write("two\\n")
    with open("log.txt", "w", encoding="utf-8") as f:
        f.write("three\\n")
    with open("log.txt", encoding="utf-8") as f:
        print(f.read().splitlines())
    """, "What does the print line show?", ["['one', 'two', 'three']", "['three']", "['two', 'three']"], 1,
    "Mode 'w' truncates the file to empty the moment it opens, before you write anything. 'a' adds to the end. So the third open threw away 'one' and 'two'. Opening with 'w' by mistake is a silent, permanent data loss: use 'x' to fail if the file already exists.",
    {3: "Mode 'a' opens for appending: writes go to the end.", 5: "Mode 'w' empties the file as it opens. one and two are gone already.",
     7: "No mode given means 'r': read text."}),
  P("read() uses up the file", "A file object remembers its position.",
    """
    with open("data.txt", "w", encoding="utf-8") as f:
        f.write("a\\nb\\n")
    with open("data.txt", encoding="utf-8") as f:
        first = f.read()
        second = f.read()
    print(repr(second))
    """, "What does print(repr(second)) show?", ["'a\\nb\\n'", "''", "None"], 1,
    "Reading moves the file position forward. The first read() goes to the end, so the second has nothing left and returns an empty string, not None. Call f.seek(0) to go back to the start, or just keep the first result.",
    {4: "read() returns the whole file and leaves the position at the end.", 5: "Nothing left after the end: an empty string."}),
  P("Lines keep their newline", "readlines() versus splitlines().",
    """
    with open("data.txt", "w", encoding="utf-8") as f:
        f.write("a\\nb\\n")
    with open("data.txt", encoding="utf-8") as f:
        lines = f.readlines()
    print(lines)
    """, "What does print(lines) show?", ["['a', 'b']", "['a\\n', 'b\\n']", "['a\\n', 'b\\n', '']"], 1,
    "readlines() and for line in f keep the newline at the end of each line, so you usually call line.strip() or line.rstrip('\\n'). f.read().splitlines() gives the lines without newlines.",
    {4: "Each item still ends in \\n."}),
  P("CSV gives you strings", "Adding up a score read from a CSV file.",
    """
    import csv
    with open("scores.csv", "w", newline="", encoding="utf-8") as f:
        f.write("name,score\\nAda,95\\n")
    with open("scores.csv", newline="", encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    print(row["score"] + row["score"])
    """, "What does the print line show?", ["190", "9595", "TypeError"], 1,
    "The csv module never converts types: every value is a string, so + joins '95' and '95'. Convert explicitly with int(row['score']). Always open CSV files with newline='', or you can get blank rows on Windows.",
    {5: "DictReader uses the header row as keys. Look at the values: '95' is a string."}),
  P("JSON changes your types", "A round trip through json.dumps and json.loads.",
    """
    import json
    data = {1: (2, 3)}
    text = json.dumps(data)
    back = json.loads(text)
    print(back)
    """, "What does print(back) show?", ["{1: (2, 3)}", "{'1': [2, 3]}", "{1: [2, 3]}"], 1,
    "JSON only has string keys and arrays, so the int key becomes '1' and the tuple becomes a list. Data that goes through JSON doesn't always come back as the same Python types: convert it back yourself, or validate it with a schema.",
    {3: "text is now the JSON string. The key is quoted, and the tuple is an array.", 4: "Parsed back into new Python objects."}),
  P("pathlib pieces", "Building a path and taking it apart.",
    """
    from pathlib import Path
    p = Path("data") / "reports" / "2026.csv"
    print(p.name, p.stem, p.suffix, p.parent.name)
    """, "What does the print line show?", ["2026.csv 2026 .csv reports", "2026.csv 2026 csv data", "2026 2026.csv .csv reports"], 0,
    "The / operator joins path parts with the right separator for the OS. name is the last part, stem is name without the suffix, suffix keeps its dot, and parent is everything before the last part.",
    {2: "One path object. Nothing on disk is touched."}),
  P("Ask forgiveness for missing files", "Reading a file that isn't there.",
    """
    from pathlib import Path
    try:
        text = Path("missing.txt").read_text(encoding="utf-8")
    except FileNotFoundError as e:
        print(type(e).__name__, e.filename)
    """, "What does the print line show?", ["FileNotFoundError missing.txt", "OSError missing.txt", "Nothing: text is ''"], 0,
    "Trying the open and catching FileNotFoundError (EAFP) beats checking exists() first, which can go stale between the check and the open. The exception carries the filename, so the message can say what was missing.",
    {3: "The file doesn't exist, so read_text raises FileNotFoundError."}),
 ]),

dict(id="web", t="Web requests", notes=["Python - Web Requests"],
 blurb="What requests builds before it sends anything: URLs, bodies, headers, status checks, errors and retries. No page touches the network.",
 pages=[
  P("params builds the URL", "requests can show you the exact request it would send, without sending it: prepare() builds it.",
    """
    import requests
    req = requests.Request("GET", "https://api.test/search",
                           params={"q": "red fish", "page": 2})
    p = req.prepare()
    print(p.url)
    """, "What does print(p.url) show?",
    ["https://api.test/search?q=red fish&page=2", "https://api.test/search?q=red+fish&page=2", "https://api.test/search"], 1,
    "params is turned into a query string and URL-encoded for you: the space becomes +, and the int 2 becomes the text 2. Never glue query strings together by hand with f-strings: a space, & or = in a value breaks the URL or changes its meaning.",
    {2: "A Request is only a description. Nothing is sent.", 4: "prepare() builds the final URL, headers and body."}),
  P("json= or data=", "Two POSTs with the same dict.",
    """
    import requests
    url = "https://api.test/items"
    a = requests.Request("POST", url, json={"n": 1}).prepare()
    b = requests.Request("POST", url, data={"n": 1}).prepare()
    print(a.headers["Content-Type"])
    print(b.headers["Content-Type"], b.body)
    """, "What does the last print show?",
    ["application/json {\"n\": 1}", "application/x-www-form-urlencoded n=1", "text/plain {'n': 1}"], 1,
    "json= serialises the dict to JSON and sets Content-Type: application/json. data= with a dict sends an HTML-form body (n=1) with a form content type. An API that expects JSON often answers a form body with 400 or 415, so pick json= for JSON APIs.",
    {3: "json= turns the dict into JSON text.", 4: "data= with a dict makes a form body instead."}, chk="last"),
  P("404 is not an exception", "A response object with an error status. (Built by hand here, so nothing is fetched.)",
    """
    import requests
    r = requests.Response()
    r.status_code = 404
    print(r.ok)
    try:
        r.raise_for_status()
        print("carried on")
    except requests.HTTPError:
        print("HTTPError")
    """, "What are the two printed lines?", ["True / carried on", "False / HTTPError", "False / carried on"], 1,
    "requests returns 4xx and 5xx responses normally; it only raises for network failures. r.ok is False for any status of 400 or more, but nothing stops your code from carrying on with an error page. Call r.raise_for_status() right after the request so a bad status becomes an HTTPError.",
    {3: "In real code this comes back from requests.get(). The call itself didn't fail.", 6: "raise_for_status() raises HTTPError for 4xx and 5xx."}, chk="all"),
  P("Order your excepts", "A ConnectTimeout is raised. Which handler catches it?",
    """
    from requests.exceptions import ConnectionError, ConnectTimeout, Timeout
    try:
        raise ConnectTimeout("server too slow to accept")
    except ConnectionError:
        print("ConnectionError")
    except Timeout:
        print("Timeout")
    """, "What does it print?", ["ConnectionError", "Timeout", "Both, one per line"], 0,
    "ConnectTimeout is a subclass of both ConnectionError and Timeout. Python runs the first except clause that matches, so here the timeout is handled as a connection error and the Timeout branch never runs. Put the more specific case first: except Timeout before except ConnectionError.",
    {3: "Raised by hand here. In real code a slow server does this."}),
  P("Session headers merge", "A Session holds defaults that every request made through it gets.",
    """
    import requests
    s = requests.Session()
    s.headers["X-Team"] = "study"
    req = requests.Request("GET", "https://api.test",
                           headers={"Accept": "application/json"})
    p = s.prepare_request(req)
    print("X-Team" in p.headers, "Accept" in p.headers)
    """, "What does the print show?", ["True True", "False True", "True False"], 0,
    "The session's headers and the request's own headers are merged, and the request's value wins on a clash. Sessions also reuse the TCP connection to the same host, which makes repeated calls much faster. Put shared settings like auth and default headers on the session once.",
    {3: "Every request made through s gets this header.", 6: "prepare_request merges the session defaults into the request."}),
  P("Retry skips POST", "urllib3's Retry decides which failures are safe to try again.",
    """
    from urllib3.util import Retry
    retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[503])
    print(retry.is_retry("GET", 503), retry.is_retry("POST", 503))
    """, "What does the print show?", ["True True", "True False", "False False"], 1,
    "By default Retry only repeats idempotent methods (GET, HEAD, PUT, DELETE, OPTIONS, TRACE). A POST might have been processed before the error, so retrying it could create the order twice. Add POST to allowed_methods only if the endpoint is safe to repeat, for example with an idempotency key.",
    {2: "Up to 3 retries, waiting longer each time, when the status is 503."}),
  P("urlencode and lists", "The standard library way to build a query string.",
    """
    from urllib.parse import urlencode
    params = {"tags": ["a", "b"]}
    print(urlencode(params, doseq=True))
    """, "What does the print show?", ["tags=a&tags=b", "tags=a,b", "tags=%5B%27a%27%2C+%27b%27%5D"], 0,
    "With doseq=True, a list becomes one key=value pair per item, which is what most APIs expect. Without it, urlencode calls str() on the list and encodes the text \"['a', 'b']\". That's the third choice, and it's almost never what the server wants. requests' params= repeats the key by default.",
    {}),
  P("Pulling a URL apart", "urlparse splits a URL into named parts.",
    """
    from urllib.parse import urlparse, parse_qs
    u = urlparse("https://api.example.com:8443/v1/users?id=7#top")
    print(u.hostname, u.port, u.path, parse_qs(u.query))
    """, "What does the print show?",
    ["api.example.com 8443 /v1/users {'id': ['7']}", "api.example.com:8443 8443 /v1/users {'id': 7}", "api.example.com 8443 /v1/users?id=7 {'id': '7'}"], 0,
    "hostname drops the port, port is an int, and path stops before the ?. parse_qs returns a list for every key, because a key can repeat, and every value is a string. Use parse_qs(...)['id'][0] and convert it yourself.",
    {}),
 ]),

dict(id="secrets", t="Secrets management", notes=["Python - Secrets Management"],
 blurb="Reading secrets from the environment, and the quiet ways they leak: None, strings, reprs, error messages and predictable randomness. Every secret here is fake.",
 pages=[
  P("get() fails quietly", "Reading an API key that isn't set. (STUDYBOOK_DEMO_KEY is a made-up name, so it is missing.)",
    """
    import os
    key = os.environ.get("STUDYBOOK_DEMO_KEY")
    header = f"Bearer {key}"
    print(header)
    """, "What does print(header) show?", ["KeyError: 'STUDYBOOK_DEMO_KEY'", "Bearer None", "Bearer "], 1,
    "get() returns None for a missing variable, and the f-string turns that into the text 'None'. The app carries on and sends 'Bearer None', and you find out much later from a confusing 401. Use get() only for optional settings.",
    {2: "Missing, so key is None. No error yet.", 3: "None becomes the text 'None' inside the f-string."}),
  P("[] fails loudly", "The same missing key, read with square brackets.",
    """
    import os
    try:
        key = os.environ["STUDYBOOK_DEMO_KEY"]
    except KeyError as e:
        print("missing", e)
    """, "What does it print?", ["missing 'STUDYBOOK_DEMO_KEY'", "missing None", "Nothing: key is None"], 0,
    "os.environ[...] raises KeyError for a missing variable, so a required secret that was never set stops the app at startup, with the variable's name in the message, instead of failing later somewhere else. Read required secrets once at startup this way.",
    {3: "Missing, so this raises KeyError straight away."}),
  P("Environment values are strings", "A plain dict stands in for os.environ here, so no real variables are read. Like os.environ, every value is a string.",
    """
    env = {"DEBUG": "False", "MAX_RETRIES": "3"}
    debug = bool(env["DEBUG"])
    retries = env["MAX_RETRIES"] * 2
    print(debug, retries)
    """, "What does the print show?", ["False 6", "True 33", "True 6"], 1,
    "Every environment value is text. bool() of any non-empty string is True, even 'False', and multiplying a string repeats it. Convert explicitly: env['DEBUG'].lower() in ('1', 'true', 'yes') and int(env['MAX_RETRIES']), or let a settings library such as pydantic-settings validate them.",
    {2: "'False' is a non-empty string, so it's truthy.", 3: "A string times 2 repeats it."}),
  P("The repr gives it away", "Printing a config object, for example in a debug log.",
    """
    from dataclasses import dataclass, field
    @dataclass
    class Config:
        url: str
        token: str = field(repr=False)
    cfg = Config("https://api.test", "FAKE-token-123")
    print(cfg)
    """, "What does print(cfg) show?",
    ["Config(url='https://api.test', token='FAKE-token-123')", "Config(url='https://api.test')", "<Config object>"], 1,
    "A dataclass's default repr includes every field, so logging the object logs the secret, and a log is usually far less protected than a secret store. field(repr=False) leaves that field out of the repr, but the value is still on the object for your code to use. pydantic's SecretStr does the same job.",
    {5: "repr=False: this field stays out of print, logs and error reports.", 6: "The token is still stored on the object."}),
  P("Secrets in error messages", "A login fails and the error message includes the token.",
    """
    def connect(token):
        raise ConnectionError(f"login failed for token {token}")
    try:
        connect("FAKE-token-123")
    except ConnectionError as e:
        print(e)
    """, "What does print(e) show?", ["login failed for token FAKE-token-123", "login failed for token ***", "ConnectionError"], 0,
    "The f-string bakes the token into the exception message, so it ends up in the traceback, the log and your error-tracking tool, and stays there. Say which credential failed, not what it is: 'login failed for API_KEY'.",
    {2: "The secret is now part of the error message."}),
  P("Mask before you log", "When you need to tell keys apart in logs, show only the end.",
    """
    def mask(secret):
        return "*" * (len(secret) - 4) + secret[-4:]
    print(mask("FAKE-token-1234"))
    """, "What does the print show?", ["FAKE***********", "***********1234", "***************"], 1,
    "Keeping the last 4 characters is enough to tell which key was used, or to match it to a rotation record, without exposing it. Don't keep more than a few: a short key with most of it shown can be guessed.",
    {}),
  P("random is predictable", "Two runs of random with the same seed, and a token from secrets.",
    """
    import random, secrets
    random.seed(42)
    a = random.randint(0, 10**6)
    random.seed(42)
    b = random.randint(0, 10**6)
    print(a == b, len(secrets.token_hex(16)))
    """, "What does the print show?", ["False 16", "True 32", "True 16"], 1,
    "random is designed to be repeatable: the same seed gives the same numbers, and its output can be predicted after watching enough of it. Never use it for tokens, passwords or reset links. secrets uses the OS's cryptographic source. token_hex(16) is 16 random bytes, written as 32 hex characters.",
    {5: "Same seed, same number: look at a and b in the diagram.", 6: "The token itself isn't stored anywhere here: only its length is printed."}),
 ]),

dict(id="versioning", t="Versioning", notes=["Python - Versioning"],
 blurb="Comparing version numbers correctly, what ~= really allows, and why an unpinned dependency changes under you.",
 pages=[
  P("3.10 is less than 3.9?", "Comparing Python versions written as text, then as numbers.",
    """
    new, old = "3.10", "3.9"
    as_floats = float(new), float(old)
    print(new > old, as_floats[0] > as_floats[1])
    """, "What does the print show?", ["True True", "False False", "False True"], 1,
    "Strings compare character by character: '1' comes before '9', so '3.10' sorts first. As a float, 3.10 is the same number as 3.1, which is less than 3.9. A version is a list of separate numbers, not one decimal.",
    {2: "Look at the floats in the diagram: 3.10 became 3.1."}),
  P("Compare as tuples", "Split the version on dots and turn each part into an int.",
    """
    def parse(v):
        return tuple(int(p) for p in v.split("."))
    a = parse("3.10")
    b = parse("3.9")
    print(a > b, a)
    """, "What does the print show?", ["True (3, 10)", "False (3, 10)", "True (3.1,)"], 0,
    "Tuples compare item by item: 3 equals 3, then 10 > 9. This is how sys.version_info works: it's a tuple, so sys.version_info >= (3, 10) is the right way to check the running Python. Never compare sys.version, which is a string.",
    {3: "Look at a in the diagram: two separate ints."}),
  P("Short tuples in checks", "Checking a full version (major, minor, micro) against a two-part minimum, as in if sys.version_info >= (3, 10).",
    """
    minimum = (3, 10)
    new_python = (3, 10, 0)
    old_python = (3, 9, 18)
    print(new_python >= minimum, old_python >= minimum)
    """, "What does the print show?", ["True False", "False False", "True True"], 0,
    "When the items you compared are equal, the longer tuple counts as larger, so (3, 10, 0) >= (3, 10) is True. 3.9.18 is a later patch, but its minor version 9 is still less than 10. Check against (major, minor) and patch numbers never get in the way.",
    {}),
  P("What ~= allows", "A tiny version of pip's compatible-release rule: at least the base version, and the same prefix except the last part.",
    """
    def parse(v):
        return tuple(int(p) for p in v.split("."))
    def compatible(v, base):
        v, b = parse(v), parse(base)
        return v >= b and v[:len(b) - 1] == b[:len(b) - 1]
    print(compatible("2.31.5", "2.31.0"),
          compatible("2.32.0", "2.31.0"),
          compatible("2.32.0", "2.31"))
    """, "What does the print show?", ["True False True", "True True True", "True False False"], 0,
    "~=2.31.0 fixes the first two parts, so 2.31.x is allowed and 2.32 isn't. ~=2.31 has only two parts, so only the 2 is fixed, and 2.32 (in fact any 2.x from 2.31 up) is allowed. How many parts you write changes what you get.",
    {5: "Compare all parts except the last: that prefix must match."}),
  P("Hand-rolled parsing breaks", "The same simple parser, given a release candidate.",
    """
    def parse(v):
        return tuple(int(p) for p in v.split("."))
    try:
        parse("2.0.0rc1")
    except ValueError:
        print("ValueError")
    """, "What does it print?", ["(2, 0, 0)", "ValueError", "(2, 0, 0, 'rc1')"], 1,
    "Real version strings have pre-releases (rc1, b2), post-releases, dev builds and local tags, as PEP 440 defines. int('0rc1') fails. In real code, use packaging.version.Version('2.0.0rc1'), which also knows that 2.0.0rc1 sorts before 2.0.0.",
    {2: "int('0rc1') can't parse the rc part."}),
  P("Unpinned means it can change", "A tiny resolver: from all published releases, pick the highest that meets >= 2.31.0, the way pip does.",
    """
    def parse(v):
        return tuple(int(p) for p in v.split("."))
    def pick(releases, minimum):
        ok = [r for r in releases if parse(r) >= parse(minimum)]
        return max(ok, key=parse)
    releases = ["2.30.0", "2.31.0", "2.32.3"]
    today = pick(releases, "2.31.0")
    releases.append("3.0.0")
    later = pick(releases, "2.31.0")
    print(today, later)
    """, "What does the print show?", ["2.32.3 2.32.3", "2.32.3 3.0.0", "2.31.0 2.31.0"], 1,
    ">=2.31.0 has no upper limit, so as soon as 3.0.0 is published, a fresh install picks it up, breaking changes and all, without you changing a line. Pin exact versions in a lockfile (pip freeze, uv lock) for reproducible installs, and give library dependencies a ceiling such as <3.",
    {8: "A new major version is published.", 9: "Same rule, different result."}),
 ]),

dict(id="testing", t="Testing", notes=["Python - Testing"],
 blurb="Asserts, test isolation and unittest.mock: what a fake really records, and the ways a test can pass when it shouldn't.",
 pages=[
  P("Tests that share state", "Two tiny tests and a loop that runs them in order, the way a test runner would.",
    """
    CART = []
    def test_add():
        CART.append("apple")
        assert len(CART) == 1
    def test_add_again():
        CART.append("pear")
        assert len(CART) == 1
    for test in (test_add, test_add_again):
        try:
            test()
            print(test.__name__, "passed")
        except AssertionError:
            print(test.__name__, "FAILED")
    """, "What are the two printed lines?",
    ["test_add passed / test_add_again passed", "test_add passed / test_add_again FAILED", "test_add FAILED / test_add_again FAILED"], 1,
    "Both tests change the same module-level list, so the second test sees the apple the first one left behind. Each test passes on its own and fails only in this order: an order-dependent failure. Give each test fresh state, through a fixture or a local variable.",
    {1: "One list, shared by every test in the file.", 4: ["One item: passes.", "Two items: the apple from the first test is still there."]}, chk="all"),
  P("Floats and ==", "Checking the result of a sum.",
    """
    import math
    total = 0.1 + 0.2
    print(total == 0.3, math.isclose(total, 0.3))
    """, "What does the print show?", ["True True", "False True", "False False"], 1,
    "0.1 and 0.2 can't be stored exactly in binary, so total is 0.30000000000000004. Comparing floats with == makes tests flaky. Use math.isclose, pytest.approx(0.3) or assertAlmostEqual.",
    {2: "Look at total in the diagram: it isn't exactly 0.3."}),
  P("A Mock says yes to everything", "A fake API client, and a typo in the method name.",
    """
    from unittest.mock import Mock
    client = Mock()
    client.fetch.return_value = {"id": 1}
    result = client.fecth(1)
    print(type(result).__name__)
    """, "What does the print show?", ["dict", "Mock", "AttributeError"], 1,
    "A plain Mock invents any attribute you ask for, so client.fecth(1) quietly returns another Mock instead of failing. A test built on that can pass while the real code would crash. The next page shows the fix.",
    {3: "This configures client.fetch, spelled correctly.", 4: "fecth is a typo, but Mock creates it on the spot."}),
  P("spec catches the typo", "The same typo with a mock that knows the real class.",
    """
    from unittest.mock import Mock
    class Client:
        def fetch(self, user_id): ...
    client = Mock(spec=Client)
    try:
        client.fecth(1)
    except AttributeError:
        print("AttributeError")
    """, "What does it print?", ["AttributeError", "Nothing: it returns a Mock", "TypeError"], 0,
    "spec=Client limits the mock to attributes the real Client has, so a typo fails the way it would against the real object. create_autospec(Client) goes further and checks the call arguments too. Use a spec on mocks of your own classes.",
    {4: "The mock only allows names that Client actually has.", 6: "fecth isn't on Client, so this raises."}),
  P("Mocks record every call", "Checking how many times a fake was called.",
    """
    from unittest.mock import Mock
    send = Mock()
    send("ada@example.test")
    send("ada@example.test")
    print(send.call_count)
    try:
        send.assert_called_once_with("ada@example.test")
        print("ok")
    except AssertionError:
        print("AssertionError")
    """, "What are the two printed lines?", ["1 / ok", "2 / AssertionError", "2 / ok"], 1,
    "Every call is recorded: call_count, call_args (the last call) and call_args_list (all of them). assert_called_once_with checks the count as well as the arguments, so a duplicate send, like a double email, fails the test. assert_called_with only checks the last call.",
    {3: "Watch call_count in the diagram.", 7: "Right arguments, but two calls, not one."}, chk="all"),
  P("side_effect scripts a fake", "A mock that succeeds once, then times out.",
    """
    from unittest.mock import Mock
    get = Mock(side_effect=[200, TimeoutError("slow")])
    print(get())
    try:
        get()
    except TimeoutError:
        print("timed out")
    """, "What are the two printed lines?", ["200 / 200", "200 / timed out", "timed out / 200"], 1,
    "A list for side_effect hands out one item per call, and raises any item that is an exception. That is how you test retry and error paths without a flaky real service. side_effect can also be one exception, or a function the mock calls.",
    {3: "First call: the first item.", 5: "Second call: the item is an exception, so the mock raises it."}, chk="all"),
  P("Chained return values", "Faking requests.get(url).json() in one line.",
    """
    from unittest.mock import Mock
    get = Mock()
    get.return_value.json.return_value = {"status": "ok"}
    data = get("https://api.test").json()
    print(data["status"], get.call_args)
    """, "What does the print show?",
    ["ok call('https://api.test')", "ok None", "AttributeError: return_value"], 0,
    "get.return_value is the fake response that get() returns. Its .json is another mock, and that one's return_value is your dict. call_args shows how get was called, so you can assert on the URL too.",
    {3: "This sets up the response object and its json() in one go.", 4: "get() returns the fake response, and .json() returns the dict."}),
  P("Patch where it's looked up", "patch swaps a name for the duration of a with block. But which name?",
    """
    import os
    from os.path import basename
    from unittest.mock import patch
    with patch("os.path.basename", return_value="FAKE"):
        print(os.path.basename("a/b.txt"), basename("a/b.txt"))
    """, "What does the print show?", ["FAKE FAKE", "FAKE b.txt", "b.txt b.txt"], 1,
    "patch replaces the attribute basename on the os.path module. The from-import on line 2 made a second name that still points at the original function, so it's unaffected. Patch the name where the code under test looks it up: patch('myapp.services.basename'), not where it's defined.",
    {2: "A second name, bound to the original function right now.", 4: "Only os.path.basename is swapped. This module's own basename name is not."}),
 ]),

dict(id="oopfp", t="OOP vs functional style", notes=["Python - OOP vs Functional Programming"],
 blurb="State inside objects versus pure functions and new values: where each one hides surprises.",
 pages=[
  P("Same input, different output", "A function that keeps a running total in a global.",
    """
    total = 0
    def add_to_total(amount):
        global total
        total += amount
        return total
    print(add_to_total(5), add_to_total(5))
    """, "What does the print show?", ["5 5", "5 10", "10 10"], 1,
    "add_to_total is impure: its result depends on state outside it, and it changes that state. The same call gives a different answer each time, so it's hard to test and to reason about. A pure version takes the total in and returns the new one: add(total, 5).",
    {6: "Watch total in the global frame change between the two calls."}),
  P("The constructor kept your list", "Two carts built from the same starting list.",
    """
    class Cart:
        def __init__(self, items):
            self.items = items
        def add(self, item):
            self.items.append(item)
    shared = []
    a = Cart(shared)
    b = Cart(shared)
    a.add("tea")
    print(b.items)
    """, "What does print(b.items) show?", ["[]", "['tea']", "AttributeError"], 1,
    "self.items = items stores the caller's list, not a copy, so both carts and shared are one list. Encapsulation only protects state the object really owns: copy mutable arguments as they come in, with self.items = list(items).",
    {3: ["a.items points at the same list as shared.", "Now b.items does too. Three names, one list."], 9: "Changes the one list that all three names point at."}),
  P("A get method that changes things", "A getter that sorts in place and hands back its own list.",
    """
    class Scores:
        def __init__(self, items):
            self.items = items
        def get_sorted(self):
            self.items.sort()
            return self.items
    s = Scores([3, 1, 2])
    top = s.get_sorted()
    top.append(99)
    print(s.items)
    """, "What does print(s.items) show?", ["[3, 1, 2]", "[1, 2, 3]", "[1, 2, 3, 99]"], 2,
    "Two hidden side effects. sort() rearranged the object's own data, and the method returned that same list, so top is an alias of s.items. A get method should only read: return sorted(self.items), a new list, and leave self alone.",
    {5: "sort() reorders self.items in place.", 6: "Returns the object's own list, not a copy.", 9: "top and s.items are the same list."}),
  P("Frozen: make a new one", "A frozen dataclass can't be changed, so you build an updated copy.",
    """
    from dataclasses import dataclass, replace
    @dataclass(frozen=True)
    class Point:
        x: int
        y: int
    p = Point(1, 2)
    q = replace(p, x=5)
    print(p.x, q.x, p is q)
    """, "What does the print show?", ["5 5 True", "1 5 False", "5 5 False"], 1,
    "replace() builds a new Point with the fields you name changed and the rest copied. p is untouched, which is the functional idea: produce new values instead of changing old ones. Anything holding p can rely on it never changing.",
    {7: "A second Point object. p is unchanged."}),
  P("Frozen is shallow", "A frozen dataclass that holds a list.",
    """
    from dataclasses import dataclass
    @dataclass(frozen=True)
    class Invoice:
        items: list
    inv = Invoice(["tea"])
    inv.items.append("cake")
    print(inv.items)
    """, "What does the print show?", ["['tea']", "['tea', 'cake']", "FrozenInstanceError"], 1,
    "frozen stops you rebinding the field (inv.items = [...] raises FrozenInstanceError), but the list it points at is still a normal mutable list. For real immutability, store immutable things: a tuple instead of a list, a frozenset instead of a set.",
    {6: "Not assigning to the field, just changing the list it points at. Allowed."}),
  P("Closure or object?", "The same discount, once as a closure and once as a class.",
    """
    def apply_discount(rate):
        def discount(price):
            return price * (1 - rate)
        return discount
    class Discount:
        def __init__(self, rate):
            self.rate = rate
        def __call__(self, price):
            return price * (1 - self.rate)
    f = apply_discount(0.1)
    d = Discount(0.1)
    d.rate = 0.5
    print(d(100), f(100))
    """, "What does the print show?", ["90.0 90.0", "50.0 90.0", "50.0 50.0"], 1,
    "Both hold a rate and both are called like functions. The object's rate is a public attribute anyone can change later. The closure's rate sits in a cell that outside code can't rebind. Use a closure for fixed configuration, and a class when the state is meant to change or there are several operations.",
    {11: "The closure keeps rate in a cell. Look at the function's box.", 13: "Anyone holding d can change its behaviour."}),
  P("Compose runs left to right", "A small compose helper, with the steps in a different order.",
    """
    from functools import reduce
    def compose(*funcs):
        return reduce(lambda f, g: lambda x: g(f(x)), funcs)
    clean = compose(str.title, str.lower)
    print(clean("hello WORLD"))
    """, "What does the print show?", ["Hello World", "hello world", "HELLO WORLD"], 1,
    "This compose applies the functions in the order listed: title() first gives 'Hello World', then lower() undoes it. Pipelines read nicely, but the order is easy to get wrong and hard to step through in a debugger. A few named intermediate variables are often clearer.",
    {4: "clean is one function wrapping both steps. Nothing has run yet."}),
 ]),

dict(id="matching", t="Pattern matching", notes=["Python - Sum Types and Structural Pattern Matching"],
 blurb="match and case: capture patterns, class patterns and mapping patterns.",
 pages=[
  P("A bare name captures", "The number one match gotcha.",
    """
    NOT_FOUND = 404
    code = 200
    match code:
        case NOT_FOUND:
            print("missing", NOT_FOUND)
    """, "What does the print line show?", ["missing 200", "missing 404", "Nothing is printed"], 0,
    "A bare name in a case is a capture pattern: it matches anything and binds it. It overwrote NOT_FOUND with 200. Compare against constants with a dotted name like HTTPStatus.NOT_FOUND.",
    {4: "The case captured code into NOT_FOUND. Look at the global: it changed to 200."}),
  P("Class patterns", "Match the type and pull out fields.",
    """
    from dataclasses import dataclass
    @dataclass
    class Rect:
        w: int
        h: int
    match Rect(2, 3):
        case Rect(w=1):
            print("thin")
        case Rect(w=w, h=h):
            print(w * h)
    """, "What does it print?", ["thin", "6", "Nothing is printed"], 1,
    "Rect(w=1) checks the type and that w equals 1: it fails. Rect(w=w, h=h) matches any Rect and binds its fields to w and h.",
    {}),
  P("Mapping patterns ignore extras", "A dict with more keys than the pattern.",
    """
    event = {"type": "click", "x": 1, "extra": 9}
    match event:
        case {"type": "click", "x": x}:
            print("click", x)
        case _:
            print("no match")
    """, "What does it print?", ["click 1", "no match", "KeyError"], 0,
    "Mapping patterns check only the listed keys. Extra keys are ignored. Add **rest to capture them.",
    {}),
  P("Strings are not sequences here", "A two-letter string against a two-item sequence pattern.",
    """
    match "ab":
        case [first, second]:
            print("sequence")
        case str():
            print("string")
    """, "What does it print?", ["sequence", "string", "Nothing is printed"], 1,
    "Sequence patterns deliberately skip str, bytes and bytearray, so 'ab' is not split into letters. It falls through to the str() class pattern.",
    {}),
 ]),

dict(id="typehints", t="Type hints", notes=["Python - Type Hints"],
 blurb="Hints are for tools and readers. Python itself does not check them.",
 pages=[
  P("Hints are not enforced", "Passing the wrong type.",
    """
    def double(x: int) -> int:
        return x * 2
    print(double("ab"))
    """, "What does the print line show?", ["abab", "TypeError", "4"], 0,
    "Python ignores hints at run time. 'ab' * 2 is 'abab', so it just works. A type checker such as mypy or pyright would flag this call before you run it.",
    {}),
  P("isinstance and generics", "Checking the element type at run time.",
    """
    ok = isinstance([1], list)
    bad = isinstance([1], list[int])
    """, "What happens on line 2?", ["bad is True", "bad is False", "TypeError"], 2,
    "Generic parameters are erased at run time, so isinstance can only check list, not list[int]. Python raises TypeError rather than give a misleading answer.",
    {}),
 ]),

dict(id="generators", t="Generators and iterators", notes=["Python - Generators and Iterators"], new=True,
 blurb="Functions that pause at yield, and the iterator protocol under every for loop.",
 pages=[
  P("A generator pauses", "When does the body start running?",
    """
    def gen():
        print("start")
        yield 1
        print("middle")
        yield 2
    g = gen()
    print("made")
    print(next(g))
    """, "What is printed, in order?", ["start / made / 1", "made / start / 1", "made / start / 1 / middle"], 1,
    "Calling a generator function runs none of its body. It returns a paused generator. next() runs it up to the first yield, then it pauses again. 'middle' never prints, because nothing asked for a second value.",
    {6: "The body has not started. g is a generator in the created state.", 8: "next() runs the body to the first yield."}, chk="all"),
  P("StopIteration", "What next() does when an iterator runs out.",
    """
    it = iter([1, 2])
    a = next(it)
    b = next(it)
    c = next(it)
    """, "What happens on line 4?", ["c is None", "StopIteration", "c is 1 again"], 1,
    "An iterator signals the end by raising StopIteration. A for loop catches that for you. Use next(it, default) to get a default instead of the exception.",
    {}),
  P("A lazy range", "A generator with a loop.",
    """
    def count_up(n):
        i = 0
        while i < n:
            yield i
            i += 1
    print(list(count_up(3)), list(count_up(0)))
    """, "What does the print line show?", ["[0, 1, 2] []", "[0, 1, 2, 3] [0]", "[1, 2, 3] []"], 0,
    "Each yield hands one value to list() and pauses. When the while loop ends, the function returns, which ends the generator. count_up(0) yields nothing.",
    {}),
  P("zip stops early", "Two iterables of different lengths.",
    """
    pairs = list(zip([1, 2, 3], "ab"))
    print(pairs)
    """, "What does the print line show?", ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "ValueError"], 0,
    "zip stops at the shortest input and silently drops the rest. Use zip(..., strict=True) (3.10+) to get an error instead, or itertools.zip_longest to pad.",
    {}),
 ]),
]
