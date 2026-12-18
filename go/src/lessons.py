"""Lesson content for the Go study book. Notes are keyed by 1-based line number.
A note can be a list: one entry per time that line runs.

Every snippet is built as a whole program: trace.py adds `package main` and the import lines for the
standard packages it uses (see PKGS in trace.py), then a //line directive so line numbers match.
"""


def P(t, intro, code, q, ch, ans, why, notes=None, chk="last"):
    return dict(t=t, intro=intro, code=code, q=q, ch=ch, ans=ans, why=why, notes=notes or {}, chk=chk)


CHAPTERS = [
dict(id="basics", t="Variables, types and zero values", notes=["Go - Variables and Types"],
 blurb="Every Go variable has a type and starts at that type's zero value. Go is strict: no mixing types and no unused variables.",
 pages=[
  P("Zero values", "None of these variables is given a value. What do they hold?",
    r"""
    func main() {
        var n int
        var s string
        var ok bool
        var p *int
        fmt.Println(n, s == "", ok, p)
    }
    """, "What does Println show?", ["0 true false <nil>", "nil nil nil nil", "A compile error: the variables have no value"], 0,
    "Go never leaves memory uninitialised. Every type has a zero value: 0 for numbers, \"\" for strings, false for bools, and nil for pointers, slices, maps, channels, functions and interfaces. Good Go types are designed so that their zero value is ready to use.",
    {2: "var with no value gives the zero value: 0.", 5: "A pointer's zero value is nil."}),
  P("Integer division", "Two ints divide as ints.",
    r"""
    func main() {
        a := 7
        b := 2
        fmt.Println(a/b, float64(a)/float64(b))
    }
    """, "What does Println show?", ["3.5 3.5", "3 3.5", "3 3"], 1,
    "a := 7 makes a an int. int / int drops the remainder, so a/b is 3. To divide as floats, convert both sides with float64(...). := declares and assigns in one go, and the type comes from the value.",
    {2: ":= declares a and picks its type from the value: int."}),
  P("No mixing types", "Go will not convert between number types for you.",
    r"""
    func main() {
        n := 2
        f := 1.5
        fmt.Println(n * f)
    }
    """, "What does the compiler say?", ["Nothing: it prints 3", "invalid operation: n * f (mismatched types int and float64)", "It prints 3.0"], 1,
    "Python and C quietly convert int to float in mixed arithmetic. Go refuses: you must write float64(n) * f. It is more typing, but a conversion is never hidden. (A constant such as 2 * f is fine: untyped constants adapt to the other side.)",
    {4: "The compiler stops here."}),
  P("Unused variables are errors", "y is declared and never used.",
    r"""
    func main() {
        x := 1
        y := 2
        fmt.Println(x)
    }
    """, "What does the compiler say?", ["Nothing: it prints 1", "declared and not used: y", "A warning, then it prints 1"], 1,
    "An unused local variable is a compile error in Go, and so is an unused import. It keeps code tidy, but it is annoying while you experiment: assign the value to the blank identifier, _ = y, for a moment.",
    {3: "The compiler stops here."}),
  P(":= in a block makes a new variable", "x := 2 inside the if block. Which x is printed?",
    r"""
    func main() {
        x := 1
        if true {
            x := 2
            x++
        }
        fmt.Println(x)
    }
    """, "What does Println show?", ["1", "2", "3"], 0,
    "Inside the block, x := 2 declares a new x that shadows the outer one until the block ends. x++ changes the inner x. This bites people with err: err := ... inside an if makes a new err, and the outer one stays nil. go vet -shadow can find it.",
    {4: "A new x, only inside this block. The outer x is hidden.", 7: "The block is over: the outer x is back, still 1."}),
  P("Fixed sizes wrap around", "A uint8 holds 0 to 255.",
    r"""
    func main() {
        var b uint8 = 255
        b++
        fmt.Println(b)
    }
    """, "What does Println show?", ["256", "0", "A panic: overflow"], 1,
    "Go's integer types have fixed sizes and wrap around on overflow, with no error: 255 + 1 is 0 in a uint8. int is 64 bits on 64-bit machines, so it is the usual choice. byte is another name for uint8.",
    {3: "255 + 1 does not fit in 8 bits: it wraps to 0."}),
 ]),

dict(id="control", t="Control flow", notes=["Go - Control Flow"],
 blurb="for is Go's only loop. range gives copies, switch does not fall through, and defer runs at the end.",
 pages=[
  P("range gives you copies", "Change v inside the loop. Does nums change?",
    r"""
    func main() {
        nums := []int{1, 2, 3}
        for _, v := range nums {
            v *= 10
        }
        fmt.Println(nums)
    }
    """, "What does Println show?", ["[1 2 3]", "[10 20 30]", "[10 2 3]"], 0,
    "range copies each element into v. Changing v changes the copy, not the slice. The next page shows the fix.",
    {3: ["v is a copy of nums[0].", "v is a copy of nums[1].", "v is a copy of nums[2].", "The loop is done."], 4: "This changes the copy only."}),
  P("Use the index to change it", "Same loop, but it writes through the index.",
    r"""
    func main() {
        nums := []int{1, 2, 3}
        for i := range nums {
            nums[i] *= 10
        }
        fmt.Println(nums)
    }
    """, "What does Println show?", ["[1 2 3]", "[10 20 30]", "[10 2 3]"], 1,
    "With one variable, range gives only the index. nums[i] is the element itself, in the backing array, so the change sticks. Use this form whenever the loop must change elements.",
    {4: "nums[i] is the real element, not a copy."}),
  P("switch does not fall through", "No break anywhere. Compare with C.",
    r"""
    func main() {
        n := 1
        switch n {
        case 1:
            fmt.Println("one")
        case 2:
            fmt.Println("two")
        default:
            fmt.Println("other")
        }
    }
    """, "What is printed, line by line?", ["one", "one / two", "one / two / other"], 0,
    "A Go case ends by itself: there is no fall-through, so no break is needed. If you really want to run the next case, write fallthrough. A case can also list several values: case 1, 2:.",
    {4: "switch jumps to case 1, runs it, and is done."}, chk="all"),
  P("defer runs last, in reverse", "Three defers in a loop, then a print.",
    r"""
    func main() {
        for i := range 3 {
            defer fmt.Println("deferred", i)
        }
        fmt.Println("end")
    }
    """, "What is printed, line by line?", ["deferred 0 / deferred 1 / deferred 2 / end", "end / deferred 2 / deferred 1 / deferred 0", "end / deferred 0 / deferred 1 / deferred 2"], 1,
    "defer schedules a call for when the function returns. The arguments are worked out now (i is 0, 1, 2), but the calls wait on a stack, so they run last-in, first-out. The common use is cleanup straight after you open something: f, _ := os.Open(...); defer f.Close(). range 3 counts 0, 1, 2 (Go 1.22 and later).",
    {3: ["Schedules Println(\"deferred\", 0) for later. Nothing prints yet.", "Schedules a second call, with 1.", "Schedules a third call, with 2."], 5: "main is about to return, so the deferred calls run now, newest first."},
    chk="all"),
  P("for is also while", "Go has no while keyword.",
    r"""
    func main() {
        n := 1
        for n < 100 {
            n *= 2
        }
        fmt.Println(n)
    }
    """, "What does Println show?", ["64", "100", "128"], 2,
    "for with only a condition is a while loop, and for {} with nothing is a loop forever (leave it with break or return). n doubles until it is no longer below 100: 64 is below, so it doubles once more to 128.",
    {3: ["", "", "", "", "", "", "", "128 < 100 is false, so the loop ends."]}),
 ]),

dict(id="functions", t="Functions and closures", notes=["Go - Functions and Closures"],
 blurb="Functions return several values, take any number of arguments, and can capture variables as closures.",
 pages=[
  P("Multiple return values", "divmod returns two ints at once.",
    r"""
    func divmod(a, b int) (int, int) {
        return a / b, a % b
    }

    func main() {
        q, r := divmod(17, 5)
        fmt.Println(q, r)
    }
    """, "What does Println show?", ["3 2", "3.4 0", "2 3"], 0,
    "A Go function can return several values, and the caller unpacks them in order. The most common pair is (result, error). Use _ to ignore one you don't need: q, _ := divmod(17, 5).",
    {6: "q gets the first result and r the second."}),
  P("A closure keeps its variable", "counter returns a function that uses n.",
    r"""
    func counter() func() int {
        n := 0
        return func() int {
            n++
            return n
        }
    }

    func main() {
        next := counter()
        next()
        next()
        fmt.Println(next())
    }
    """, "What does Println show?", ["1", "3", "0"], 1,
    "The function literal uses n, so n lives on after counter returns: the closure keeps it. Each call to next changes the same n. Call counter() again and you get a second, independent n.",
    {2: "n belongs to this call of counter.", 10: "next is the inner function. It carries n with it."}),
  P("Each loop pass has its own variable", "Three closures, made in a loop. Python's version of this prints 2 2.",
    r"""
    func main() {
        var fs []func() int
        for i := range 3 {
            fs = append(fs, func() int { return i })
        }
        fmt.Println(fs[0](), fs[2]())
    }
    """, "What does Println show?", ["2 2", "0 2", "3 3"], 1,
    "Since Go 1.22, each pass of a for loop gets a new i, so each closure captures its own copy. Before Go 1.22 all three shared one i and this printed 3 3, a classic bug. Python's closures still share the variable, which is why the Python book's 'late binding' page prints 2 2.",
    {4: ["The first closure captures this pass's i: 0.", "A new i (1) for this pass.", "A new i (2) for this pass."]}),
  P("Variadic functions", "nums ...int collects any number of ints into a slice.",
    r"""
    func sum(nums ...int) int {
        total := 0
        for _, n := range nums {
            total += n
        }
        return total
    }

    func main() {
        xs := []int{1, 2, 3}
        fmt.Println(sum(), sum(xs...))
    }
    """, "What does Println show?", ["0 6", "An error: sum needs an argument", "0 [1 2 3]"], 0,
    "Inside sum, nums is a []int. With no arguments it is nil, and ranging over nil runs zero times, so the first call returns 0. xs... passes an existing slice as the arguments. fmt.Println itself is variadic: func Println(a ...any).",
    {}),
 ]),

dict(id="pointers", t="Pointers", notes=["Go - Pointers"],
 blurb="Go passes everything by value. A pointer lets a function change the caller's variable. There is no pointer arithmetic.",
 pages=[
  P("Pass by value", "double changes n. Does that reach x?",
    r"""
    func double(n int) {
        n *= 2
    }

    func main() {
        x := 5
        double(x)
        fmt.Println(x)
    }
    """, "What does Println show?", ["5", "10", "A compile error"], 0,
    "Every argument is copied into the new frame. n is a copy of x, so doubling n leaves x alone. The same is true for structs and arrays: the whole value is copied.",
    {2: "Only the copy in double's frame changes."}),
  P("Pass a pointer", "&x is the address of x. *n follows it.",
    r"""
    func double(n *int) {
        *n *= 2
    }

    func main() {
        x := 5
        double(&x)
        fmt.Println(x)
    }
    """, "What does Println show?", ["5", "10", "The address of x"], 1,
    "n is still a copy, but a copy of the address. *n follows it to main's x. The diagram writes the pointer as &x; real addresses change from run to run, so the book never shows them.",
    {2: "*n is main's x, so x becomes 10."}),
  P("Returning a pointer to a local is safe", "In C this is a bug. In Go?",
    r"""
    type Point struct{ X, Y int }

    func newPoint() *Point {
        p := Point{1, 2}
        return &p
    }

    func main() {
        pt := newPoint()
        pt.X = 10
        fmt.Println(*pt)
    }
    """, "What does Println show?", ["{10 2}", "{1 2}", "A crash"], 0,
    "The compiler sees that p is still used after newPoint returns, so it puts p on the heap instead of the stack (escape analysis), and the garbage collector frees it later. pt.X works without writing (*pt).X: Go follows a pointer to a struct for you.",
    {5: "Safe in Go: p moves to the heap because its address escapes.", 10: "pt.X is short for (*pt).X."}),
  P("nil pointer panic", "n.Next is nil. Then we read through it.",
    r"""
    type Node struct {
        Val  int
        Next *Node
    }

    func main() {
        n := &Node{Val: 1}
        fmt.Println(n.Next.Val)
    }
    """, "What happens?", ["It prints 0", "panic: runtime error: invalid memory address or nil pointer dereference", "A compile error"], 1,
    "Reading through a nil pointer is a run-time panic, not a compile error. The panic stops the program and prints a stack trace (cut here). Check for nil before you follow a pointer that might not be set.",
    {7: "Next was not set, so it is nil.", 8: "Following nil: the program panics."}),
 ]),

dict(id="slices", t="Arrays and slices", notes=["Go - Arrays and Slices"],
 blurb="An array is a fixed row of values. A slice is a small header (pointer, len, cap) that shares a backing array. Most Go surprises live here.",
 pages=[
  P("Arrays are values", "b := a with an array.",
    r"""
    func main() {
        a := [3]int{1, 2, 3}
        b := a
        b[0] = 99
        fmt.Println(a[0])
    }
    """, "What does Println show?", ["1", "99", "A compile error"], 0,
    "An array's size is part of its type ([3]int), and an array is a value: b := a copies all three ints. In the diagram both arrays sit inline in the frame. Arrays are rare in Go code; slices are everywhere.",
    {3: "b gets its own copy of all three ints."}),
  P("Slices share", "The same code with a slice.",
    r"""
    func main() {
        a := []int{1, 2, 3}
        b := a
        b[0] = 99
        fmt.Println(a[0])
    }
    """, "What does Println show?", ["1", "99", "A compile error"], 1,
    "A slice is a header: a pointer to a backing array, a length and a capacity. b := a copies the header, so both point at the same array. This is like Python's b = a for lists.",
    {2: "a is a header pointing at a backing array of 3 ints.", 3: "b copies the header. Both arrows reach the same array.", 4: "Writes into the shared array."}),
  P("A sub-slice shares too", "nums[1:3] makes a window onto nums.",
    r"""
    func main() {
        nums := []int{10, 20, 30, 40}
        mid := nums[1:3]
        mid[0] = 0
        fmt.Println(nums)
    }
    """, "What does Println show?", ["[10 20 30 40]", "[10 0 30 40]", "[0 20 30 40]"], 1,
    "Slicing does not copy. mid starts at nums[1] (the diagram says from [1]) and has len 2, but its cap runs to the end of the array: 3. mid[0] is nums[1]. In Python, nums[1:3] makes a new list.",
    {3: "mid is a window on the same array, starting at index 1."}),
  P("append may move to a new array", "a has no spare capacity. Watch the arrows after append.",
    r"""
    func main() {
        a := []int{1, 2, 3}
        b := a
        a = append(a, 4)
        a[0] = 99
        fmt.Println(b[0])
    }
    """, "What does Println show?", ["99", "1", "4"], 1,
    "a's array is full (len 3, cap 3), so append makes a bigger array, copies the values over, and returns a header that points at it. b still points at the old array. Always write a = append(a, ...), and don't count on two slices staying linked after an append.",
    {4: "No room: append copies into a new, bigger array. a moves; b stays.", 5: "Changes only the new array."}),
  P("append into spare capacity", "base has room for 10. Two appends to the same base.",
    r"""
    func main() {
        base := make([]int, 3, 10)
        x := append(base, 1)
        y := append(base, 2)
        fmt.Println(x[3], y[3])
    }
    """, "What does Println show?", ["1 2", "2 2", "1 1"], 1,
    "base has len 3 and cap 10, so append writes into slot 3 of the same array without copying. x and y both use that slot, and the second append overwrites the first. Neither append changed base's own len. Use slices.Clone or a full slice expression base[:3:3] when you need independent results.",
    {3: "Room to spare: 1 is written into slot 3 of base's array.", 4: "The same slot 3 again: x now sees 2 as well."}),
  P("copy makes an independent slice", "copy moves the values into a new array.",
    r"""
    func main() {
        a := []int{1, 2, 3}
        b := make([]int, len(a))
        n := copy(b, a)
        b[0] = 99
        fmt.Println(a[0], n)
    }
    """, "What does Println show?", ["99 3", "1 3", "1 0"], 1,
    "make([]int, 3) gives b its own zeroed array, and copy(dst, src) copies the values across, returning how many it copied. Now the two slices are independent. slices.Clone(a) does both steps in one call.",
    {3: "b has its own array of three zeros.", 4: "copy moves the values. There are still two arrays."}),
  P("nil slice or empty slice", "Both have length 0.",
    r"""
    func main() {
        var a []int
        b := []int{}
        fmt.Println(a == nil, b == nil, len(a), len(b))
        a = append(a, 1)
        fmt.Println(a)
    }
    """, "What is printed, line by line?", ["true false 0 0 / [1]", "true true 0 0 / [1]", "true false 0 0 / panic"], 0,
    "var a []int is a nil slice: no backing array at all. []int{} is empty but not nil. Both have len 0, both work with range and append, so most code treats them the same. One difference: encoding/json writes a nil slice as null and an empty one as [].",
    {2: "nil: no backing array yet.", 5: "append on a nil slice is fine: it makes the array."}, chk="all"),
 ]),

dict(id="strings", t="Strings, bytes and runes", notes=["Go - Strings, Bytes and Runes"],
 blurb="A Go string is a read-only row of bytes, usually UTF-8. len counts bytes; range walks runes (Unicode code points).",
 pages=[
  P("len counts bytes", "é takes two bytes in UTF-8.",
    r"""
    func main() {
        s := "héllo"
        fmt.Println(len(s), utf8.RuneCountInString(s))
    }
    """, "What does Println show?", ["5 5", "6 5", "5 6"], 1,
    "Strings are bytes. 'é' is two bytes in UTF-8, so len gives 6. To count characters, count runes: utf8.RuneCountInString, or len([]rune(s)). Python's len counts characters instead.",
    {}),
  P("range walks runes", "Look at the indexes range gives.",
    r"""
    func main() {
        for i, r := range "hé!" {
            fmt.Println(i, string(r))
        }
    }
    """, "What is printed, line by line?", ["0 h / 1 é / 2 !", "0 h / 1 é / 3 !", "0 h / 1 Ã / 2 © / 3 !"], 1,
    "range over a string decodes UTF-8: r is a rune (an int32 code point) and i is the byte index where it starts. é starts at byte 1 and takes two bytes, so ! is at byte 3. The diagram shows r as a number, because a rune is one.",
    {2: ["i = 0, r = 'h' (104).", "i = 1, r = 'é' (233). It takes two bytes.", "i = 3: byte 2 was the second half of é."]}, chk="all"),
  P("Indexing gives a byte", "s[0] is not a one-letter string.",
    r"""
    func main() {
        s := "go"
        fmt.Println(s[0], string(s[0]))
    }
    """, "What does Println show?", ["g g", "103 g", "\"g\" g"], 1,
    "s[0] is the byte 103, the code for 'g', and Println prints a byte as a number. string(...) turns it back into text. For non-ASCII text, index runes, not bytes.",
    {}),
  P("Strings can't be changed", "Try to change the first letter.",
    r"""
    func main() {
        s := "hello"
        s[0] = 'j'
        fmt.Println(s)
    }
    """, "What does the compiler say?", ["Nothing: it prints jello", "cannot assign to s[0] (neither addressable nor a map index expression)", "A panic at run time"], 1,
    "Go strings are immutable, so the compiler rejects the write. Because they can't change, the diagram draws them inline like numbers, as the Python book does. The next page shows how to edit text.",
    {3: "The compiler stops here."}),
  P("Edit through []byte", "Convert, change, convert back.",
    r"""
    func main() {
        s := "hello"
        b := []byte(s)
        b[0] = 'j'
        fmt.Println(s, string(b))
    }
    """, "What does Println show?", ["jello jello", "hello jello", "hello hello"], 1,
    "[]byte(s) copies the bytes into a new, changeable array, so the string is untouched. string(b) copies them back into a new string. Each conversion copies, so in a loop build text with strings.Builder instead.",
    {3: "A new byte array: a copy of the string's bytes (104 is 'h').", 4: "Only the copy changes."}),
  P("strings.Builder", "Build text piece by piece without making a new string each time.",
    r"""
    func main() {
        var sb strings.Builder
        for i := range 3 {
            fmt.Fprintf(&sb, "%d,", i)
        }
        fmt.Println(strings.TrimSuffix(sb.String(), ","))
    }
    """, "What does Println show?", ["0,1,2,", "0,1,2", "012"], 1,
    "s += x in a loop makes a new string every time. A strings.Builder appends to one growing byte slice, and String() hands it over at the end. Its zero value is ready to use. TrimSuffix removes the final comma; strings.Join is simpler when you already have a slice.",
    {4: ["The Builder's byte slice grows: \"0,\".", "\"0,1,\"", "\"0,1,2,\""]}),
 ]),

dict(id="maps", t="Maps", notes=["Go - Maps"],
 blurb="A map is a hash table. Missing keys give the zero value, maps are shared when passed, and the order of a range is random.",
 pages=[
  P("Missing keys give zero", "bob is not in the map.",
    r"""
    func main() {
        ages := map[string]int{"ann": 30}
        fmt.Println(ages["bob"])
        v, ok := ages["bob"]
        fmt.Println(v, ok)
    }
    """, "What is printed, line by line?", ["0 / 0 false", "panic: key not found", "nil / nil false"], 0,
    "Reading a missing key is not an error: you get the value type's zero value. That makes counting easy (counts[w]++), but you can't tell 'missing' from 'stored 0'. The comma-ok form tells you: ok is false when the key is not there.",
    {4: "The comma-ok form: ok says whether the key was there."}, chk="all"),
  P("Maps are shared", "addOne gets the map as an argument.",
    r"""
    func addOne(m map[string]int) {
        m["x"]++
    }

    func main() {
        m := map[string]int{"x": 1}
        addOne(m)
        fmt.Println(m["x"])
    }
    """, "What does Println show?", ["1", "2", "A compile error"], 1,
    "A map value is a pointer to the hash table inside. Passing it copies the pointer, so both frames reach the same table: see the two arrows. Changes made in addOne are seen by main. Slices are half-shared like this; maps are fully shared.",
    {2: "m in this frame points at main's table."}),
  P("Writing to a nil map panics", "var m map[string]int is nil.",
    r"""
    func main() {
        var m map[string]int
        fmt.Println(m["a"])
        m["a"] = 1
    }
    """, "What happens at line 4?", ["It works: m now has one key", "panic: assignment to entry in nil map", "A compile error"], 1,
    "A nil map behaves like an empty map for reading, so line 3 prints 0. Writing needs a real table, so it panics. Make maps with make(map[string]int) or a literal {} before you write to them. A struct with a map field needs this too.",
    {3: "Reading a nil map is fine: zero value.", 4: "Writing to a nil map panics."}),
  P("Sort the keys", "The order of range over a map is random, on purpose.",
    r"""
    func main() {
        m := map[string]int{"b": 2, "c": 3, "a": 1}
        keys := slices.Sorted(maps.Keys(m))
        fmt.Println(keys)
    }
    """, "What does Println show?", ["[a b c]", "[b c a]", "Different on every run"], 0,
    "Go randomises map order so that nobody depends on it. When order matters, collect the keys and sort them: maps.Keys gives the keys, and slices.Sorted collects and sorts them (Go 1.23+). The diagram sorts keys too, so it stays the same between runs.",
    {3: "keys is a new, sorted slice."}),
  P("Counting with a map", "The zero value makes counting short.",
    r"""
    func main() {
        counts := map[string]int{}
        for _, w := range strings.Fields("a b a c a") {
            counts[w]++
        }
        fmt.Println(counts["a"], len(counts))
    }
    """, "What does Println show?", ["3 3", "3 5", "1 3"], 0,
    "counts[w]++ reads the current count (0 for a new word), adds 1 and stores it. strings.Fields splits on any run of whitespace. len of a map is its number of keys.",
    {4: "A new key starts at 0, so ++ makes it 1."}),
 ]),

dict(id="structs", t="Structs", notes=["Go - Structs"],
 blurb="A struct is a value: assigning it copies the fields. Fields that are slices or maps still share what they point at.",
 pages=[
  P("Assignment copies a struct", "In Python, b = a would share one object.",
    r"""
    type Point struct{ X, Y int }

    func main() {
        a := Point{1, 2}
        b := a
        b.X = 99
        fmt.Println(a.X)
    }
    """, "What does Println show?", ["1", "99", "A compile error"], 0,
    "A struct is a value, so b := a copies both fields. Changing b leaves a alone. Use a pointer (&a) when you want to share one struct.",
    {5: "b is a separate copy."}),
  P("A copy shares its slices", "Team holds a slice. Copy the team, change a member.",
    r"""
    type Team struct {
        Name    string
        Members []string
    }

    func main() {
        a := Team{"red", []string{"ann", "bob"}}
        b := a
        b.Name = "blue"
        b.Members[0] = "zoe"
        fmt.Println(a.Name, a.Members[0])
    }
    """, "What does Println show?", ["red ann", "red zoe", "blue zoe"], 1,
    "b := a copies the fields, and the Members field is a slice header, so the copy points at the same backing array. Name is separate, Members is shared: a shallow copy, as with Python's copy(). Copy the slice too (slices.Clone) for a deep copy.",
    {8: "Both structs' Members arrows reach one array.", 9: "Name is a string, copied: only b changes.", 10: "Writes into the shared array: a sees it too."}),
  P("Comparing structs", "== on structs, and on pointers to them.",
    r"""
    type Point struct{ X, Y int }

    func main() {
        a := Point{1, 2}
        b := Point{1, 2}
        fmt.Println(a == b, &a == &b)
    }
    """, "What does Println show?", ["true true", "true false", "false false"], 1,
    "== on structs compares every field, so a == b is true. &a == &b compares two addresses, which differ. A struct that holds a slice, map or function can't use == at all: the compiler refuses.",
    {6: "a == b compares the fields. &a == &b compares addresses."}),
  P("Embedding promotes fields and methods", "Dog embeds Animal: it has no field name, just the type.",
    r"""
    type Animal struct{ Name string }

    func (a Animal) Hello() string {
        return "I am " + a.Name
    }

    type Dog struct {
        Animal
        Breed string
    }

    func main() {
        d := Dog{Animal{"Rex"}, "lab"}
        fmt.Println(d.Name, d.Hello())
    }
    """, "What does Println show?", ["Rex I am Rex", "A compile error: Dog has no field Name", "Rex I am"], 0,
    "An embedded field's fields and methods are promoted: d.Name means d.Animal.Name, and d.Hello() calls d.Animal.Hello(). This is composition, not inheritance: Hello's receiver is the inner Animal, and it knows nothing about Dog.",
    {13: "Dog holds a whole Animal inside it, plus Breed.", 4: "The receiver a is a copy of d.Animal."}),
 ]),

dict(id="methods", t="Methods and your own types", notes=["Go - Methods and Types"],
 blurb="Any named type can have methods. The receiver is just the first argument: a copy, or a pointer if you want to change the original.",
 new=True,
 pages=[
  P("A method on your own type", "Celsius is a float64 with a name, and a method.",
    r"""
    type Celsius float64

    func (c Celsius) ToF() float64 {
        return float64(c)*9/5 + 32
    }

    func main() {
        t := Celsius(100)
        fmt.Println(t.ToF())
    }
    """, "What does Println show?", ["100", "212", "A compile error: float64 has no methods"], 1,
    "type Celsius float64 makes a new type with float64's values and operators, and you can add methods to it. t.ToF() passes t as the receiver c. You can't add methods to a type from another package (not even float64), so you name your own.",
    {8: "Celsius(100) converts the number to the new type.", 4: "c is the receiver: a copy of t."}),
  P("A value receiver gets a copy", "Inc changes c.n. Twice.",
    r"""
    type Counter struct{ n int }

    func (c Counter) Inc() {
        c.n++
    }

    func main() {
        var c Counter
        c.Inc()
        c.Inc()
        fmt.Println(c.n)
    }
    """, "What does Println show?", ["0", "1", "2"], 0,
    "A value receiver works on a copy, exactly like any other argument. Each call increments its own copy, which is thrown away when the method returns. The next page fixes it with one character.",
    {4: ["Changes the copy in Inc's frame.", "Changes a fresh copy, again."]}),
  P("A pointer receiver changes the original", "The same method, with *Counter.",
    r"""
    type Counter struct{ n int }

    func (c *Counter) Inc() {
        c.n++
    }

    func main() {
        var c Counter
        c.Inc()
        c.Inc()
        fmt.Println(c.n)
    }
    """, "What does Println show?", ["0", "1", "2"], 2,
    "With a pointer receiver the method gets &c (see the diagram), so c.n++ changes main's c. You still write c.Inc(): Go takes the address for you because c is a variable. Rule of thumb: if any method needs a pointer receiver, give them all one.",
    {4: "c here is &c from main: this changes main's counter."}),
  P("String() changes how fmt prints", "fmt looks for a String() method.",
    r"""
    type Money int

    func (m Money) String() string {
        return fmt.Sprintf("$%d.%02d", int(m)/100, int(m)%100)
    }

    func main() {
        price := Money(1999)
        fmt.Println(price)
    }
    """, "What does Println show?", ["1999", "$19.99", "Money(1999)"], 1,
    "Money has a String() string method, so it satisfies the fmt.Stringer interface, and fmt calls it when printing. It is Go's version of Python's __str__. String runs inside fmt, which the debugger steps over, so you don't see its frame here.",
    {9: "Println finds the String method and calls it."}),
  P("Methods on a slice type", "You can't add a method to []int, but you can to a named slice type.",
    r"""
    type IntList []int

    func (l IntList) Sum() int {
        total := 0
        for _, n := range l {
            total += n
        }
        return total
    }

    func main() {
        nums := IntList{1, 2, 3}
        fmt.Println(nums.Sum(), len(nums))
    }
    """, "What does Println show?", ["6 3", "A compile error: len needs a slice", "6 6"], 0,
    "IntList is still a slice, so len, range and indexing work, and now it has methods too. The receiver l is a copy of the slice header, which shares the backing array: a value receiver can change elements, but not the length.",
    {}),
  P("A method value binds the receiver", "inc := c.Inc saves the method and its receiver together.",
    r"""
    type Counter struct{ n int }

    func (c *Counter) Inc() {
        c.n++
    }

    func main() {
        var c Counter
        inc := c.Inc
        inc()
        inc()
        fmt.Println(c.n)
    }
    """, "What does Println show?", ["0", "2", "A compile error"], 1,
    "c.Inc without brackets is a method value: a function with the receiver (&c, since Inc has a pointer receiver) already bound. Calling inc() is c.Inc(). It is handy for callbacks, like Python's bound methods.",
    {9: "inc remembers &c and the method Inc."}),
 ]),

dict(id="interfaces", t="Interfaces", notes=["Go - Interfaces"],
 blurb="An interface is a set of methods. Any type that has them satisfies it, without saying so. An interface value holds a type and a value.",
 pages=[
  P("Satisfied without saying so", "Rect and Circle never mention Shape.",
    r"""
    type Shape interface {
        Area() float64
    }

    type Rect struct{ W, H float64 }

    func (r Rect) Area() float64 {
        return r.W * r.H
    }

    type Circle struct{ R float64 }

    func (c Circle) Area() float64 {
        return 3 * c.R * c.R
    }

    func main() {
        shapes := []Shape{Rect{2, 3}, Circle{1}}
        total := 0.0
        for _, s := range shapes {
            total += s.Area()
        }
        fmt.Println(total)
    }
    """, "What does Println show?", ["6", "9", "A compile error: Rect does not implement Shape"], 1,
    "Both types have an Area() float64 method, so both are Shapes; there is no implements keyword. s.Area() calls the method of whatever type s holds: 6 for the rectangle plus 3 for the circle (with pi rounded to 3 to keep the numbers small).",
    {18: "Each slot holds an interface value: a type plus a value.", 21: ["Calls Rect's Area.", "Calls Circle's Area."]}),
  P("A type switch", "Do different things for different dynamic types.",
    r"""
    func describe(v any) string {
        switch x := v.(type) {
        case int:
            return fmt.Sprintf("int %d", x)
        case string:
            return "string " + x
        default:
            return "something else"
        }
    }

    func main() {
        fmt.Println(describe(42), describe("hi"), describe(1.5))
    }
    """, "What does Println show?", ["int 42 string hi something else", "42 hi 1.5", "int 42 string hi float 1.5"], 0,
    "any is the empty interface: every type satisfies it. switch x := v.(type) checks the type inside v, and in each case x has that type. 1.5 is a float64, which has no case, so default runs.",
    {}),
  P("Type assertions", "Get the value back out of an interface.",
    r"""
    func main() {
        var v any = "hello"
        n, ok := v.(int)
        fmt.Println(n, ok)
        s := v.(string)
        fmt.Println(s)
    }
    """, "What is printed, line by line?", ["0 false / hello", "panic", "hello false / hello"], 0,
    "v.(int) asks: is there an int inside v? With the comma-ok form a wrong guess gives the zero value and false. Without ok, a wrong guess panics, so use the one-value form only when you are sure, as on line 5.",
    {3: "v holds a string, not an int: n is 0 and ok is false.", 5: "Right type: s is \"hello\"."}, chk="all"),
  P("A nil pointer in an interface is not nil", "find returns a nil *MyErr as an error.",
    r"""
    type MyErr struct{}

    func (e *MyErr) Error() string {
        return "my error"
    }

    func find() error {
        var p *MyErr
        return p
    }

    func main() {
        err := find()
        fmt.Println(err == nil)
    }
    """, "What does Println show?", ["true", "false", "A panic"], 1,
    "An interface value is a pair: (type, value). err holds (type *MyErr, value nil), and an interface is nil only when both halves are empty. So err != nil, even though the pointer inside is nil. The fix: return nil directly, not a typed nil pointer.",
    {9: "p is a nil *MyErr.", 13: "err holds the type *MyErr with a nil value: not a nil interface."}),
 ]),

dict(id="errors", t="Errors, panic and recover", notes=["Go - Error Handling"],
 blurb="Errors are plain values that functions return. Wrap them with %w and check them with errors.Is and errors.As. panic is for bugs.",
 pages=[
  P("Errors are values", "Atoi returns a number and an error.",
    r"""
    func main() {
        n, err := strconv.Atoi("12a")
        if err != nil {
            fmt.Println("error:", err)
            return
        }
        fmt.Println(n)
    }
    """, "What does Println show?", ["12", "error: strconv.Atoi: parsing \"12a\": invalid syntax", "panic: invalid syntax"], 1,
    "There are no exceptions. A function that can fail returns an error as its last value, and the caller checks it straight away. if err != nil { return } is the most common shape in Go code.",
    {2: "n is 0 and err describes the problem.", 5: "Handle it and leave."}),
  P("Wrap with %w, check with errors.Is", "load adds context to a known error.",
    r"""
    var ErrNotFound = errors.New("not found")

    func load(id int) error {
        return fmt.Errorf("load %d: %w", id, ErrNotFound)
    }

    func main() {
        err := load(7)
        fmt.Println(err)
        fmt.Println(errors.Is(err, ErrNotFound), err == ErrNotFound)
    }
    """, "What is printed, line by line?", ["load 7: not found / true false", "not found / true true", "load 7: not found / false false"], 0,
    "%w wraps ErrNotFound inside a new error with more context. The new error is a different value, so == fails, but errors.Is unwraps the chain and finds it. Use %v instead of %w when callers should not depend on the inner error.",
    {9: "err is a new error that wraps ErrNotFound."}, chk="all"),
  P("errors.As finds your error type", "Get the details out of a wrapped error.",
    r"""
    type HTTPError struct{ Code int }

    func (e *HTTPError) Error() string {
        return fmt.Sprintf("http %d", e.Code)
    }

    func fetch() error {
        return fmt.Errorf("fetch: %w", &HTTPError{404})
    }

    func main() {
        err := fetch()
        var he *HTTPError
        if errors.As(err, &he) {
            fmt.Println(he.Code)
        }
    }
    """, "What does Println show?", ["404", "fetch: http 404", "Nothing: As fails on a wrapped error"], 0,
    "errors.As walks the chain looking for a *HTTPError, and if it finds one, stores it in he. Then you can read its fields. Is asks 'is it this error?'; As asks 'is it this kind of error, and give it to me'.",
    {14: "As found the *HTTPError inside and stored it in he."}),
  P("recover stops a panic", "Dividing by zero panics. A deferred recover catches it.",
    r"""
    func safeDiv(a, b int) (q int, err error) {
        defer func() {
            if r := recover(); r != nil {
                err = fmt.Errorf("recovered: %v", r)
            }
        }()
        q = a / b
        return q, nil
    }

    func main() {
        q, err := safeDiv(1, 0)
        fmt.Println(q, err)
    }
    """, "What does Println show?", ["0 recovered: runtime error: integer divide by zero", "panic: runtime error: integer divide by zero", "0 <nil>"], 0,
    "The panic on line 7 skips the rest of safeDiv but still runs its deferred function. recover() there stops the panic, and since the results are named, the deferred function can set err. Use this at the edge of a program (one bad request must not kill a server), not for normal errors.",
    {7: "Divide by zero: a panic starts. The deferred function runs next."}),
 ]),

dict(id="generics", t="Generics", notes=["Go - Generics"],
 blurb="Type parameters let one function or type work with many types, checked at compile time.",
 pages=[
  P("A generic function", "Map works for any element types T and U.",
    r"""
    func Map[T, U any](xs []T, f func(T) U) []U {
        out := make([]U, 0, len(xs))
        for _, x := range xs {
            out = append(out, f(x))
        }
        return out
    }

    func main() {
        lens := Map([]string{"go", "rust"}, func(s string) int { return len(s) })
        fmt.Println(lens)
    }
    """, "What does Println show?", ["[2 4]", "[go rust]", "A compile error: missing type arguments"], 0,
    "[T, U any] declares two type parameters. Go infers them from the arguments: T is string and U is int. Inside, make([]U, 0, len(xs)) sets the capacity once, so append never has to move the array.",
    {2: "Room for every result: cap is len(xs)."}),
  P("Constraints", "cmp.Ordered allows any type that supports <.",
    r"""
    func Max[T cmp.Ordered](a, b T) T {
        if a > b {
            return a
        }
        return b
    }

    func main() {
        fmt.Println(Max(3, 7), Max("apple", "pear"))
    }
    """, "What does Println show?", ["7 pear", "7 apple", "A compile error: > on strings"], 0,
    "A constraint says what T must support. cmp.Ordered covers integers, floats and strings, so > is allowed. Strings compare byte by byte: \"pear\" > \"apple\". Go 1.21 also added built-in min and max functions.",
    {}),
  P("A generic type with methods", "Stack[T] works for any element type.",
    r"""
    type Stack[T any] struct {
        items []T
    }

    func (s *Stack[T]) Push(v T) {
        s.items = append(s.items, v)
    }

    func (s *Stack[T]) Pop() T {
        v := s.items[len(s.items)-1]
        s.items = s.items[:len(s.items)-1]
        return v
    }

    func main() {
        var s Stack[string]
        s.Push("a")
        s.Push("b")
        fmt.Println(s.Pop(), len(s.items))
    }
    """, "What does Println show?", ["b 1", "a 1", "b 2"], 0,
    "Stack[string] makes a stack of strings; the zero value is an empty stack, ready to use. Pop takes the last item and shrinks the slice. The array keeps its capacity, so the next Push reuses the space.",
    {6: ["Appends \"a\".", "Appends \"b\"."], 10: "Takes the last item.", 11: "Shrinks the length by one. The capacity stays."}),
 ]),

dict(id="goroutines", t="Goroutines and channels", notes=["Go - Goroutines and Channels"],
 blurb="go starts a function in a new goroutine. Channels pass values and wait. The trace follows main's goroutine only.",
 pages=[
  P("WaitGroup waits for goroutines", "Three goroutines each fill in one slot.",
    r"""
    func main() {
        var wg sync.WaitGroup
        results := make([]int, 3)
        for i := range 3 {
            wg.Add(1)
            go func() {
                defer wg.Done()
                results[i] = i * i
            }()
        }
        wg.Wait()
        fmt.Println(results)
    }
    """, "What does Println show?", ["[0 1 4]", "[0 0 0]", "It changes from run to run"], 0,
    "go runs the function in a new goroutine and main carries on at once. wg.Add(1) counts a goroutine in, Done counts it out, and Wait blocks until the count is 0. Each goroutine writes its own slot, so there is no conflict. Without Wait, main could print before they finish.",
    {6: ["Starts a goroutine. main does not wait for it.", "", ""], 11: "Blocks until all three have called Done."}),
  P("An unbuffered channel hands over", "The goroutine sends, main receives.",
    r"""
    func main() {
        ch := make(chan string)
        go func() {
            ch <- "ping"
        }()
        msg := <-ch
        fmt.Println(msg)
    }
    """, "What does Println show?", ["ping", "Nothing: main ends first", "A deadlock"], 0,
    "An unbuffered channel has no room: a send waits until someone receives, and a receive waits until someone sends. So <-ch blocks main until the goroutine sends. The channel both moves the value and syncs the two goroutines.",
    {6: "main waits here until the goroutine sends."}),
  P("Buffered channels, close and range", "This channel holds up to 3 values.",
    r"""
    func main() {
        ch := make(chan int, 3)
        ch <- 1
        ch <- 2
        close(ch)
        for v := range ch {
            fmt.Println(v)
        }
    }
    """, "What is printed, line by line?", ["1 / 2", "1 / 2 / 0", "A deadlock"], 0,
    "Sends to a buffered channel don't wait while there is room. close says no more values are coming. range keeps receiving until the channel is closed and empty, then ends. Only the sender should close a channel, and sending on a closed channel panics.",
    {3: "Room in the buffer, so the send does not wait.", 5: "No more sends. The values already queued can still be read."}, chk="all"),
  P("Deadlock", "An unbuffered send, with nobody to receive.",
    r"""
    func main() {
        ch := make(chan int)
        ch <- 1
        fmt.Println(<-ch)
    }
    """, "What happens?", ["It prints 1", "fatal error: all goroutines are asleep - deadlock!", "It hangs for ever"], 1,
    "The send waits for a receiver, but the only receiver is main itself, on the next line. Every goroutine is blocked, the runtime notices and stops the program. Give the channel a buffer, or receive in another goroutine.",
    {3: "main blocks here for ever: nobody else can receive."}),
  P("A mutex guards shared data", "Ten goroutines all add to one count.",
    r"""
    func main() {
        var mu sync.Mutex
        var wg sync.WaitGroup
        count := 0
        for range 10 {
            wg.Add(1)
            go func() {
                defer wg.Done()
                mu.Lock()
                count++
                mu.Unlock()
            }()
        }
        wg.Wait()
        fmt.Println(count)
    }
    """, "What does Println show?", ["10", "Less than 10, it changes", "0"], 0,
    "count++ is a read, an add and a write. Two goroutines doing it at once can lose an update (a data race). The mutex lets one goroutine in at a time, so all ten adds count. go run -race finds races you missed.",
    {14: "All ten goroutines have finished."}),
  P("select with default", "Try to receive, but don't wait.",
    r"""
    func main() {
        ch := make(chan int, 1)
        select {
        case v := <-ch:
            fmt.Println("got", v)
        default:
            fmt.Println("nothing ready")
        }
    }
    """, "What does Println show?", ["got 0", "nothing ready", "A deadlock"], 1,
    "select waits for whichever case is ready first. With a default, it never waits: if no channel is ready, default runs. The channel is empty, so nothing is ready. Without the default, this would deadlock.",
    {4: ["No case is ready, so select takes default.", ""]}),
 ]),

dict(id="files", t="Files and JSON", notes=["Go - Files and JSON"],
 blurb="os.ReadFile and os.WriteFile for whole files, encoding/json for data. Each page runs in its own temporary folder.",
 pages=[
  P("Write a file, read it back", "WriteFile and ReadFile work with whole files as []byte.",
    r"""
    func main() {
        err := os.WriteFile("note.txt", []byte("hi\n"), 0o644)
        if err != nil {
            fmt.Println(err)
            return
        }
        data, _ := os.ReadFile("note.txt")
        fmt.Printf("%q\n", string(data))
    }
    """, "What does Printf show?", ["\"hi\"", "\"hi\\n\"", "[104 105 10]"], 1,
    "ReadFile returns the exact bytes, newline included. %q prints a quoted string with escapes, which makes the \\n visible. 0o644 is the file permission (owner can write, all can read). For big files, open them and read with bufio.Scanner instead.",
    {7: "data is a byte slice: 104 105 10 is \"hi\\n\"."}),
  P("Only exported fields are encoded", "age starts with a lower-case letter.",
    r"""
    type User struct {
        Name  string `json:"name"`
        Email string `json:"email,omitempty"`
        age   int
    }

    func main() {
        b, _ := json.Marshal(User{Name: "Ann", age: 30})
        fmt.Println(string(b))
    }
    """, "What does Println show?", ["{\"name\":\"Ann\"}", "{\"name\":\"Ann\",\"email\":\"\",\"age\":30}", "{\"Name\":\"Ann\",\"age\":30}"], 0,
    "encoding/json can only see exported fields (capital first letter), so age is skipped. Tags set the JSON names, and omitempty drops Email because it is empty. In Go, the case of the first letter is how you choose public or private.",
    {8: "Marshal returns the JSON as a byte slice."}),
  P("JSON numbers become float64", "Decode into a map, then check the type.",
    r"""
    func main() {
        var m map[string]any
        json.Unmarshal([]byte(`{"n": 1}`), &m)
        _, isInt := m["n"].(int)
        fmt.Println(isInt, m["n"])
    }
    """, "What does Println show?", ["true 1", "false 1", "false 1.0"], 1,
    "Decoded into any, every JSON number becomes a float64, so the int assertion fails. It still prints as 1. Decode into a struct with typed fields to get ints, and always check the error that Unmarshal returns (this page skips it to stay short).",
    {3: "m now holds \"n\": a float64 inside an interface."}),
  P("A missing file", "Check the kind of error with errors.Is.",
    r"""
    func main() {
        _, err := os.ReadFile("missing.txt")
        fmt.Println(errors.Is(err, os.ErrNotExist))
        fmt.Println(err)
    }
    """, "What is printed, line by line?", ["true / open missing.txt: no such file or directory", "false / file not found", "panic: no such file"], 0,
    "The error wraps the operating system's error, and errors.Is matches it to os.ErrNotExist on any OS. Its text names the operation and the file, which makes logs useful.",
    {2: "err describes the failed open."}, chk="all"),
 ]),

dict(id="structures", t="Data structures in Go", notes=["Go - Data Structures"],
 blurb="A slice as a stack, a linked list, a binary search tree with methods on nil receivers, and a map as a set.",
 pages=[
  P("A slice as a stack", "append pushes. Re-slicing pops.",
    r"""
    func main() {
        stack := []int{}
        stack = append(stack, 1, 2, 3)
        top := stack[len(stack)-1]
        stack = stack[:len(stack)-1]
        fmt.Println(top, stack, cap(stack))
    }
    """, "What does Println show?", ["3 [1 2] 3", "3 [1 2] 2", "1 [2 3] 3"], 0,
    "Pushing appends at the end and popping re-slices to drop the last item. The backing array keeps its size, so cap stays 3 and the next push reuses the slot. A queue works the same way with q = q[1:], but then the array never shrinks: use a ring buffer for long-lived queues.",
    {5: "Only the length shrinks. The array still holds 3."}),
  P("A linked list", "Each new node points at the old head.",
    r"""
    type Node struct {
        Val  int
        Next *Node
    }

    func main() {
        var head *Node
        for _, v := range []int{1, 2, 3} {
            head = &Node{Val: v, Next: head}
        }
        for n := head; n != nil; n = n.Next {
            fmt.Print(n.Val, " ")
        }
        fmt.Println()
    }
    """, "What does it print?", ["1 2 3", "3 2 1", "3"], 1,
    "Each &Node{...} makes a node and points it at the current head, so the list ends up in reverse order. The second loop walks the Next pointers until nil. Go has container/list, but a slice is the right choice almost always.",
    {9: ["The first node: Next is nil.", "A new node in front.", "A new node in front."]}),
  P("A binary search tree", "Insert is a method that works even on a nil *Tree.",
    r"""
    type Tree struct {
        Val         int
        Left, Right *Tree
    }

    func (t *Tree) Insert(v int) *Tree {
        if t == nil {
            return &Tree{Val: v}
        }
        if v < t.Val {
            t.Left = t.Left.Insert(v)
        } else {
            t.Right = t.Right.Insert(v)
        }
        return t
    }

    func main() {
        var root *Tree
        for _, v := range []int{5, 3, 8} {
            root = root.Insert(v)
        }
        fmt.Println(root.Left.Val, root.Right.Val)
    }
    """, "What does Println show?", ["3 8", "8 3", "A nil pointer panic"], 0,
    "Calling a method on a nil pointer is allowed: the receiver is simply nil, and Insert checks for it. That makes the empty tree just a nil *Tree. Each call returns the (maybe new) subtree, which the caller stores back.",
    {8: "t is nil: an empty spot. Make the node here."}),
  P("A map as a set", "struct{} takes no memory, so it makes a good set value.",
    r"""
    func main() {
        seen := map[string]struct{}{}
        for _, w := range []string{"a", "b", "a"} {
            seen[w] = struct{}{}
        }
        _, ok := seen["a"]
        fmt.Println(len(seen), ok)
    }
    """, "What does Println show?", ["3 true", "2 true", "2 false"], 1,
    "Go has no set type; a map with empty values does the job. Adding a key twice keeps one entry, so len is 2. map[string]bool also works and reads nicely (if seen[w]), at the cost of one byte per key.",
    {4: ["Adds \"a\".", "Adds \"b\".", "\"a\" is already there: nothing changes."]}),
 ]),
]
