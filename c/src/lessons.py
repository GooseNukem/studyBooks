"""Lesson content for the C study book. Notes are keyed by 1-based line number.
A note can be a list: one entry per time that line runs.

Every snippet is compiled as a whole C file with gcc -std=c17 -Wall -Wextra. The usual headers
(stdio, stdlib, string, stdbool, stdint, ctype, errno, limits) are included for you by src/tb.h.
werror=True turns warnings into errors for pages about what the compiler refuses.
"""


def P(t, intro, code, q, ch, ans, why, notes=None, chk="last", werror=False):
    return dict(t=t, intro=intro, code=code, q=q, ch=ch, ans=ans, why=why, notes=notes or {}, chk=chk, werror=werror)


CHAPTERS = [
dict(id="basics", t="Variables, types and printf", notes=["C - Variables and Types"],
 blurb="Every C variable is a fixed-size box in memory with a type. The type decides the size and what arithmetic does.",
 pages=[
  P("Integer division", "Both operands are int, so the division is an int division. Watch when the .5 disappears.",
    r"""
    int main(void) {
        int a = 7;
        int b = 2;
        double avg = a / b;
        printf("%.1f\n", avg);
        return 0;
    }
    """, "What does printf show?", ["3.5", "3.0", "4.0"], 1,
    "a / b is int divided by int, so C does integer division and drops the remainder: 3. Only then is 3 converted to the double 3.0. Write (double)a / b to divide as doubles.",
    {2: "Each variable is a box in main's stack frame. It holds the value itself, not an arrow.",
     4: "7 / 2 is done in int arithmetic first: 3. The double avg gets 3.0."}),
  P("A char is a small number", "char holds one byte. 'A' is just a way to write the number 65.",
    r"""
    int main(void) {
        char c = 'A';
        c = c + 2;
        printf("%c %d\n", c, c);
        return 0;
    }
    """, "What does printf show?", ["C 67", "A2 67", "C C"], 0,
    "A char is an integer type. 'A' is 65 in ASCII, so c + 2 is 67, which is 'C'. %c prints the character and %d prints the same byte as a number.",
    {2: "'A' is stored as the number 65.", 3: "Plain integer arithmetic: 65 + 2 = 67, the code for 'C'."}),
  P("sizeof", "sizeof tells you how many bytes a type or variable takes. The sizes come from the platform, not from the value.",
    r"""
    int main(void) {
        int n = 5;
        double d = 1.5;
        char c = 'x';
        printf("%zu %zu %zu\n", sizeof n, sizeof d, sizeof c);
        return 0;
    }
    """, "What does printf show (on a 64-bit Linux PC)?", ["4 8 1", "1 1 1", "5 1.5 1"], 0,
    "sizeof gives the size of the type in bytes: int is 4, double is 8, char is always 1. It does not look at the value. The C standard only sets minimums, so int can differ on other platforms; use int32_t and friends from stdint.h when the size matters. %zu is the printf format for size_t.",
    {5: "sizeof is worked out by the compiler. Nothing is measured at run time."}),
  P("Unsigned wraps around", "An unsigned int cannot be negative. So what is 0 - 1?",
    r"""
    int main(void) {
        unsigned int u = 0;
        u = u - 1;
        printf("%u\n", u);
        return 0;
    }
    """, "What does printf show?", ["-1", "0", "4294967295"], 2,
    "Unsigned arithmetic wraps: it is done modulo 2 to the power of 32 here, so 0 - 1 becomes the largest value, 4294967295. Signed overflow is different: it is undefined behaviour, and the compiler may assume it never happens.",
    {3: "0 - 1 wraps around to the largest unsigned int."}),
  P("Integer promotion", "Two small unsigned chars are added. Where does the result land?",
    r"""
    int main(void) {
        unsigned char a = 200;
        unsigned char b = 100;
        int s = a + b;
        unsigned char c = a + b;
        printf("%d %d\n", s, c);
        return 0;
    }
    """, "What does printf show?", ["300 300", "300 44", "44 44"], 1,
    "Before arithmetic, C promotes small types (char, short) to int. So a + b is the int 300. Storing it into an int keeps 300. Storing it into an unsigned char keeps only the low 8 bits: 300 - 256 = 44.",
    {4: "a and b are promoted to int, so the sum is 300.", 5: "300 does not fit in one byte. It is cut to 300 mod 256 = 44."}),
 ]),

dict(id="control", t="Control flow", notes=["C - Control Flow"],
 blurb="if, switch and loops, and the traps in each: = versus ==, fall-through, short-circuiting and do-while.",
 pages=[
  P("= is not ==", "One character is missing in the if. C compiles it anyway.",
    r"""
    int main(void) {
        int x = 0;
        if (x = 5) {
            printf("yes %d\n", x);
        } else {
            printf("no %d\n", x);
        }
        return 0;
    }
    """, "What does the program print?", ["no 0", "yes 5", "A compile error"], 1,
    "x = 5 is an assignment, and an assignment is also an expression with a value: 5. Any non-zero value is true in C, so the if runs. gcc -Wall only warns about it. Some people write if (5 == x) so that a missing = becomes an error.",
    {3: "This assigns 5 to x, then tests the value 5, which is true."}),
  P("switch falls through", "There is no break after case 1.",
    r"""
    int main(void) {
        int n = 1;
        switch (n) {
        case 1:
            printf("one ");
        case 2:
            printf("two ");
            break;
        case 3:
            printf("three ");
        }
        printf("\n");
        return 0;
    }
    """, "What does the program print?", ["one", "one two", "one two three"], 1,
    "A case label is only a place to jump to. After the jump, C keeps running down the lines until a break or the end of the switch. So case 1 falls into case 2, and the break there stops it. Put break at the end of every case unless you mean to fall through, and say so in a comment.",
    {3: "switch jumps to the label that matches: case 1.", 7: "No break after case 1, so the code runs on into case 2.", 8: "break leaves the switch."}),
  P("Short-circuit &&", "check prints each time it runs. How many times does it run?",
    r"""
    int check(int v) {
        printf("check %d\n", v);
        return v;
    }

    int main(void) {
        if (check(0) && check(1)) {
            printf("both\n");
        }
        printf("done\n");
        return 0;
    }
    """, "What is printed, line by line?", ["check 0 / check 1 / done", "check 0 / done", "done"], 1,
    "&& stops as soon as the answer is known. check(0) returns 0 (false), so false && anything is false, and check(1) never runs. || works the same way: it stops at the first true. Code like p != NULL && p->val > 0 depends on this.",
    {7: "check(0) is false, so && skips check(1)."}, chk="all"),
  P("do-while runs at least once", "The condition is false from the start.",
    r"""
    int main(void) {
        int n = 10;
        do {
            printf("n=%d\n", n);
            n++;
        } while (n < 5);
        return 0;
    }
    """, "What does the program print?", ["Nothing", "n=10", "It loops forever"], 1,
    "A do-while checks its condition after the body, so the body always runs once. A while or for loop checks first and would print nothing here.",
    {4: "The body runs before the condition is ever checked.", 6: "Now the check: 11 < 5 is false, so the loop ends."}),
 ]),

dict(id="functions", t="Functions and the stack", notes=["C - Functions and the Stack"],
 blurb="Each call gets a new frame on the stack, holding copies of the arguments. When the function returns, the frame is gone.",
 pages=[
  P("Pass by value", "add_one changes n. Does that reach x?",
    r"""
    void add_one(int n) {
        n = n + 1;
    }

    int main(void) {
        int x = 5;
        add_one(x);
        printf("%d\n", x);
        return 0;
    }
    """, "What does printf show?", ["5", "6", "A compile error"], 0,
    "C always passes arguments by value: n is a new box in add_one's frame, holding a copy of 5. Changing n changes the copy. To change the caller's variable, pass its address (a pointer); the Pointers chapter shows how.",
    {2: "This changes n, the copy in add_one's frame. x in main is untouched.", 8: "Prints main's x, which was never changed."}),
  P("Recursion builds frames", "fact calls itself. Count the frames at the deepest point.",
    r"""
    int fact(int n) {
        if (n <= 1) {
            return 1;
        }
        return n * fact(n - 1);
    }

    int main(void) {
        printf("%d\n", fact(3));
        return 0;
    }
    """, "How many fact frames are on the stack at the deepest point?", ["1", "3", "6"], 1,
    "fact(3) calls fact(2), which calls fact(1). Each call has its own frame with its own n, so three fact frames sit on the stack at once. fact(1) returns 1, then each frame multiplies and returns as the stack unwinds. With no base case, the frames pile up until the stack overflows and the program crashes.",
    {2: ["n is 3, not the base case.", "n is 2, not the base case.", "n is 1: the base case. This is the deepest point."]}, chk="none"),
  P("static remembers", "count is declared inside the function. Is it reset on each call?",
    r"""
    int counter(void) {
        static int count = 0;
        count++;
        return count;
    }

    int main(void) {
        counter();
        counter();
        printf("%d\n", counter());
        return 0;
    }
    """, "What does printf show?", ["1", "3", "0"], 1,
    "A static local is not stored in the frame. It is created once, before main runs, and keeps its value between calls. Its initialiser = 0 runs only once. It is useful for counters, but it is shared state, so it makes functions harder to test.",
    {3: ["count is now 1. It lives outside the frame, so it survives the return.", "Still the same count: now 2.", "Now 3."]}),
  P("Returning the address of a local", "make returns a pointer to x. What is left of x after make returns?",
    r"""
    int *make(void) {
        int x = 42;
        return &x;
    }

    int main(void) {
        int *p = make();
        printf("%d\n", *p);
        return 0;
    }
    """, "What happens at printf?", ["It prints 42", "It prints 0", "Segmentation fault (the program crashed)"], 2,
    "x lives in make's frame, and that frame is gone after the return, so a pointer to it points at nothing valid. That is undefined behaviour. gcc warns about it and, as a safety measure, returns NULL here, so reading *p crashes. Other compilers may print 42 by luck. Return the value itself, or memory from malloc.",
    {7: "make returned. gcc gave back NULL instead of the address of the dead x."}),
 ]),

dict(id="pointers", t="Pointers", notes=["C - Pointers"],
 blurb="A pointer is a variable that holds the address of another variable. & takes an address, * follows it.",
 pages=[
  P("A pointer holds an address", "p is written as &x in the diagram: it holds the address of x.",
    r"""
    int main(void) {
        int x = 1;
        int *p = &x;
        *p = 7;
        printf("%d\n", x);
        return 0;
    }
    """, "What does printf show?", ["1", "7", "The address of x"], 1,
    "&x is the address of x, and int *p stores it. *p follows the address, so *p = 7 writes into x itself. In the diagram the pointer shows as &x: real addresses change from run to run, so the book never shows them.",
    {3: "p holds the address of x. We write it as &x.", 4: "*p follows the address and writes 7 into x."}),
  P("A swap that works", "Pass addresses, and the function can change the caller's variables.",
    r"""
    void swap(int *a, int *b) {
        int t = *a;
        *a = *b;
        *b = t;
    }

    int main(void) {
        int x = 1, y = 2;
        swap(&x, &y);
        printf("%d %d\n", x, y);
        return 0;
    }
    """, "What does printf show?", ["1 2", "2 1", "2 2"], 1,
    "swap still gets copies, but they are copies of the addresses. Following a copy of an address reaches the same x and y, so the changes stick. This is how C does 'pass by reference'.",
    {2: "t gets the value at a, which is main's x: 1.", 3: "Writes y's value into x, through the pointers.", 4: "Writes the saved 1 into y."}),
  P("NULL means 'points nowhere'", "Following a NULL pointer is the most common C crash.",
    r"""
    int main(void) {
        int *p = NULL;
        printf("before\n");
        *p = 1;
        printf("after\n");
        return 0;
    }
    """, "What is the last thing printed?", ["after", "before", "Segmentation fault (the program crashed)"], 2,
    "NULL is a pointer that points nowhere. Following it is undefined behaviour; on Linux the OS stops the program with a segmentation fault. Check pointers that might be NULL before you use them, especially results from malloc and fopen.",
    {4: "Writing through NULL: the OS stops the program here."}),
  P("A pointer to a pointer", "To change where the caller's pointer points, pass the address of the pointer.",
    r"""
    void clear(int **pp) {
        *pp = NULL;
    }

    int main(void) {
        int x = 5;
        int *p = &x;
        clear(&p);
        printf("%s\n", p == NULL ? "null" : "still set");
        return 0;
    }
    """, "What does printf show?", ["still set", "null", "A crash"], 1,
    "pp holds the address of p, so *pp is p itself, and *pp = NULL changes main's p. It is the same rule as swap, one level up. You will see int ** in functions that allocate or remove nodes in a list.",
    {2: "*pp is main's p. This sets it to NULL."}),
  P("const pointers", "const int * means 'a pointer to an int I promise not to change'.",
    r"""
    int main(void) {
        int x = 1;
        const int *p = &x;
        *p = 2;
        return 0;
    }
    """, "What does gcc say?", ["Nothing: x becomes 2", "error: assignment of read-only location '*p'", "Segmentation fault (the program crashed)"], 1,
    "const int *p says the int must not be changed through p. The compiler checks it and refuses to build the program. It is a promise checked at compile time, not a run-time lock: x itself is not const. Use const on pointer parameters that a function only reads.",
    {4: "The compiler stops here."}),
 ]),

dict(id="arrays", t="Arrays", notes=["C - Arrays"],
 blurb="An array is a row of boxes side by side. Its name turns into a pointer to the first box almost everywhere.",
 pages=[
  P("sizeof an array, and of an array argument", "The same array, measured in two places.",
    r"""
    void show(int a[]) {
        printf("%zu\n", sizeof a);
    }

    int main(void) {
        int nums[5] = {1, 2, 3, 4, 5};
        printf("%zu\n", sizeof nums);
        show(nums);
        return 0;
    }
    """, "What is printed, line by line?", ["20 / 20", "20 / 8", "5 / 5"], 1,
    "In main, nums is an array of 5 ints: 20 bytes. Passed to a function, the array decays to a pointer to its first element, and int a[] in a parameter list really means int *a. So sizeof a is the size of a pointer: 8. Pass the length as a separate argument.",
    {6: "The whole array lives in main's frame.", 2: "a is only a pointer to nums[0], so sizeof gives 8."}, chk="all"),
  P("Pointer arithmetic", "Adding 2 to an int pointer moves it two ints, not two bytes.",
    r"""
    int main(void) {
        int nums[3] = {10, 20, 30};
        int *p = nums;
        p = p + 2;
        printf("%d\n", *p);
        return 0;
    }
    """, "What does printf show?", ["10", "12", "30"], 2,
    "p + 2 moves by 2 * sizeof(int) bytes, to nums[2]. In fact nums[i] is defined as *(nums + i). Moving a pointer past the end of the array and reading there is undefined behaviour: C does no bounds checking.",
    {3: "The array name decays to a pointer to nums[0].", 4: "p moves two ints along, to nums[2]."}),
  P("Functions can change array elements", "Compare this with 'Pass by value' from the last chapter.",
    r"""
    void zero_first(int a[]) {
        a[0] = 0;
    }

    int main(void) {
        int nums[3] = {7, 8, 9};
        zero_first(nums);
        printf("%d\n", nums[0]);
        return 0;
    }
    """, "What does printf show?", ["7", "0", "A compile error"], 1,
    "The function gets a copy of a pointer, not a copy of the array. Following that pointer reaches main's nums, so the change sticks. Mark the parameter const int a[] when the function only reads it.",
    {2: "a points into main's array, so this writes to nums[0]."}),
  P("Counting elements", "The usual way to get an array's length.",
    r"""
    int main(void) {
        double prices[] = {1.5, 2.25, 3.0, 4.75};
        size_t n = sizeof prices / sizeof prices[0];
        double total = 0;
        for (size_t i = 0; i < n; i++) {
            total += prices[i];
        }
        printf("%zu %.2f\n", n, total);
        return 0;
    }
    """, "What does printf show?", ["32 11.50", "4 11.50", "4 11"], 1,
    "sizeof prices is 32 bytes, and each double is 8, so there are 4 elements. This only works where prices is still an array; inside a function that got it as a parameter it is a pointer, and the trick gives the wrong answer.",
    {3: "32 bytes / 8 bytes per double = 4 elements."}),
  P("2D arrays are one block", "A 2D array is rows stored one after another.",
    r"""
    int main(void) {
        int g[2][3] = {{1, 2, 3}, {4, 5, 6}};
        int *flat = &g[0][0];
        printf("%d\n", flat[3]);
        return 0;
    }
    """, "What does printf show?", ["3", "4", "An out-of-bounds crash"], 1,
    "C stores g row by row (row-major order): 1 2 3 4 5 6 in one block. flat[3] is the fourth int, which is g[1][0], 4. So g[r][c] is at position r * 3 + c.",
    {3: "flat points at the very first int of the block."}),
 ]),

dict(id="strings", t="Strings", notes=["C - Strings"],
 blurb="A C string is an array of char that ends with a zero byte, '\\0'. Nothing stores its length.",
 pages=[
  P("The hidden \\0", "Count the bytes in \"cat\".",
    r"""
    int main(void) {
        char word[] = "cat";
        printf("%zu %zu\n", sizeof word, strlen(word));
        return 0;
    }
    """, "What does printf show?", ["3 3", "4 3", "3 4"], 1,
    "The literal \"cat\" has a hidden fourth byte, '\\0', that marks the end. sizeof counts the array's bytes: 4. strlen walks along until it finds '\\0' and counts the characters before it: 3. Always leave room for the '\\0'.",
    {2: "The array gets 'c', 'a', 't' and a '\\0': four bytes."}),
  P("== compares addresses", "Two arrays with the same text.",
    r"""
    int main(void) {
        char a[] = "hi";
        char b[] = "hi";
        printf("%d %d\n", a == b, strcmp(a, b) == 0);
        return 0;
    }
    """, "What does printf show?", ["1 1", "0 1", "1 0"], 1,
    "a == b turns both arrays into pointers and compares the addresses: two different arrays, so 0 (false). strcmp compares the characters and returns 0 when they match. It is the same as Python's is versus ==.",
    {4: "a == b compares where the arrays are. strcmp compares what is in them."}),
  P("String literals are read-only", "s points at a string literal. Then we try to change it.",
    r"""
    int main(void) {
        char *s = "hello";
        s[0] = 'j';
        printf("%s\n", s);
        return 0;
    }
    """, "What happens?", ["It prints jello", "It prints hello", "Segmentation fault (the program crashed)"], 2,
    "A string literal lives in read-only memory, and s only points at it. Writing to it is undefined behaviour; on Linux the page is read-only and the program crashes. Declare such pointers as const char * so the compiler catches the mistake. The next page shows the fix.",
    {2: "s points at the literal in read-only memory.", 3: "Writing to read-only memory: the OS stops the program."}),
  P("An array gets its own copy", "Same text, but now declared as an array.",
    r"""
    int main(void) {
        char s[] = "hello";
        s[0] = 'j';
        printf("%s\n", s);
        return 0;
    }
    """, "What does printf show?", ["jello", "hello", "Segmentation fault (the program crashed)"], 0,
    "char s[] = \"hello\" makes a new 6-byte array in the frame and copies the text into it. That copy belongs to you, so you can change it. Compare the diagram with the last page: no arrow, the text sits in main's frame.",
    {2: "A real array in the frame, holding a copy of the text."}),
  P("strncpy may leave out the \\0", "strncpy copies at most n bytes. Watch the end of dst.",
    r"""
    int main(void) {
        char dst[4] = "";
        strncpy(dst, "abcdef", sizeof dst);
        dst[sizeof dst - 1] = '\0';
        printf("%s\n", dst);
        return 0;
    }
    """, "What does printf show?", ["abcdef", "abcd", "abc"], 2,
    "strncpy copied 4 bytes, 'a' 'b' 'c' 'd', and no '\\0' fitted, so dst was not a string any more (the diagram says no \\0!). Line 4 puts a '\\0' in the last slot, which cuts it to abc. snprintf, on the next page, does that for you.",
    {3: "Four bytes copied and no '\\0': dst is not a valid string yet.", 4: "Now the last byte is '\\0', so dst is \"abc\"."}),
  P("snprintf cuts safely", "snprintf never writes more than the buffer size, and tells you how much it wanted to write.",
    r"""
    int main(void) {
        char buf[8] = "";
        int n = snprintf(buf, sizeof buf, "%s-%d", "abc", 12345);
        printf("%s %d\n", buf, n);
        return 0;
    }
    """, "What does printf show?", ["abc-12345 9", "abc-123 9", "abc-123 7"], 1,
    "The full text \"abc-12345\" is 9 characters, but buf holds 8 bytes, so snprintf writes 7 characters and a '\\0'. It returns 9, the length it would have written. If the return value is >= the buffer size, the text was cut.",
    {3: "buf gets 7 characters and a '\\0'. n is the full length: 9."}),
 ]),

dict(id="structs", t="Structs", notes=["C - Structs"],
 blurb="A struct groups named fields into one value. Assigning or passing a struct copies every field.",
 pages=[
  P("Assigning a struct copies it", "In Python, b = a would share one object. In C?",
    r"""
    struct point { int x; int y; };

    int main(void) {
        struct point a = {1, 2};
        struct point b = a;
        b.x = 99;
        printf("%d\n", a.x);
        return 0;
    }
    """, "What does printf show?", ["1", "99", "A compile error"], 0,
    "A struct is a value, like an int. b = a copies every field into b's own memory, so changing b leaves a alone. Both structs sit inline in the frame: there are no arrows. To share one struct, use a pointer.",
    {5: "b gets its own copy of both fields.", 6: "Only b changes."}),
  P("Change a struct through a pointer", "-> follows a pointer and picks a field.",
    r"""
    struct point { int x; int y; };

    void move(struct point *p) {
        p->x += 10;
    }

    int main(void) {
        struct point a = {1, 2};
        move(&a);
        printf("%d\n", a.x);
        return 0;
    }
    """, "What does printf show?", ["1", "11", "10"], 1,
    "p->x is short for (*p).x: follow p, then take field x. Because move gets the address of a, it changes main's struct. Passing a pointer also avoids copying a large struct on every call.",
    {4: "p->x follows p to main's a and adds 10 to its x."}),
  P("Padding", "A char (1 byte) and an int (4 bytes). How big is the struct?",
    r"""
    struct mixed {
        char c;
        int n;
    };

    int main(void) {
        printf("%zu\n", sizeof(struct mixed));
        return 0;
    }
    """, "What does printf show?", ["5", "8", "2"], 1,
    "The CPU reads an int fastest from an address that is a multiple of 4, so the compiler adds 3 unused padding bytes after c. The struct is 8 bytes. Ordering fields from largest to smallest often saves space.",
    {}),
  P("typedef and nested arrays", "typedef gives a type a shorter name.",
    r"""
    typedef struct {
        char name[8];
        int age;
    } Person;

    int main(void) {
        Person p = {"Ada", 36};
        Person *pp = &p;
        pp->age++;
        printf("%s %d\n", p.name, p.age);
        return 0;
    }
    """, "What does printf show?", ["Ada 36", "Ada 37", "A compile error"], 1,
    "typedef struct {...} Person lets you write Person instead of struct something. The char array name lives inside the struct, so the text is part of the struct's memory. pp->age++ changes p through the pointer.",
    {7: "The text \"Ada\" is copied into the struct's own name array.", 9: "pp->age++ adds 1 to p.age through the pointer."}),
 ]),

dict(id="heap", t="Heap memory: malloc and free", notes=["C - Dynamic Memory"],
 blurb="Memory from malloc lives on the heap until you free it. The diagram draws heap blocks with arrows, and marks freed and leaked ones.",
 pages=[
  P("malloc gives you a block", "Ask for room for 3 ints, fill it in a loop, then give it back.",
    r"""
    int main(void) {
        int *nums = malloc(3 * sizeof *nums);
        for (int i = 0; i < 3; i++) {
            nums[i] = i * 10;
        }
        printf("%d\n", nums[2]);
        free(nums);
        return 0;
    }
    """, "What does printf show?", ["2", "20", "30"], 1,
    "malloc returns a pointer to a new block on the heap, or NULL if it fails (real code checks). The block outlives the function that made it, until free gives it back. sizeof *nums is the size of what nums points at, so the line stays right if the type changes.",
    {2: "A new heap block of 3 ints. nums points at it.", 7: "free gives the block back. nums still holds the old address."}),
  P("A memory leak", "p is pointed at a second block. What happens to the first?",
    r"""
    int main(void) {
        int *p = malloc(sizeof *p);
        *p = 1;
        p = malloc(sizeof *p);
        *p = 2;
        free(p);
        return 0;
    }
    """, "After line 4, what is true of the first block?", ["It was freed automatically", "It is leaked: nothing points to it", "p still points to it"], 1,
    "C has no garbage collector. The first block is still allocated, but nothing points to it any more, so it can never be freed: a leak. One leak is harmless; a leak in a loop or a long-running server eats memory. Tools such as valgrind and -fsanitize=address find them.",
    {4: "p now points at a new block. The first one is leaked.", 6: "Only the second block is freed."}, chk="none"),
  P("free does not reset the pointer", "After free(p), is p NULL?",
    r"""
    int main(void) {
        int *p = malloc(sizeof *p);
        *p = 5;
        free(p);
        printf("%s\n", p == NULL ? "NULL" : "not NULL");
        p = NULL;
        return 0;
    }
    """, "What does printf show?", ["NULL", "not NULL", "Segmentation fault (the program crashed)"], 1,
    "free gets a copy of the pointer, so it cannot change p. p still holds the old address: a dangling pointer to freed memory. Reading or writing through it is undefined behaviour. Set the pointer to NULL straight after free.",
    {4: "The block is freed, but p still points at it: a dangling pointer.", 6: "Now p can't be used by mistake."}),
  P("Double free", "The same block is freed twice.",
    r"""
    int main(void) {
        char *s = malloc(8);
        free(s);
        free(s);
        printf("done\n");
        return 0;
    }
    """, "What is the last thing printed?", ["done", "Aborted (the C library stopped the program)", "Nothing: the second free is ignored"], 1,
    "Freeing a block twice corrupts the allocator's records. Here glibc notices, prints a message and aborts the program. With other timing it might not notice, and the damage shows up later somewhere else. free(NULL) does nothing, which is one more reason to set pointers to NULL after free.",
    {4: "glibc sees the block is already free and stops the program."}),
  P("calloc and realloc", "calloc zeroes the block. realloc makes it bigger and keeps the contents.",
    r"""
    int main(void) {
        int *a = calloc(2, sizeof *a);
        a[1] = 5;
        a = realloc(a, 4 * sizeof *a);
        a[3] = 9;
        printf("%d %d\n", a[0], a[1]);
        free(a);
        return 0;
    }
    """, "What does printf show?", ["0 5", "5 0", "Garbage values"], 0,
    "calloc fills the block with zeros, so a[0] is 0. realloc may move the block to a new place, copying the old contents, and it returns the new address. If it fails it returns NULL and the old block is still yours, so real code uses a temporary pointer instead of a = realloc(a, ...).",
    {2: "calloc: 2 ints, set to zero.", 4: "realloc gives a bigger block. The first two ints are kept."}),
 ]),

dict(id="linked", t="Linked lists", notes=["C - Linked Lists"],
 blurb="Nodes on the heap, each holding a pointer to the next. Build one, walk it, and free it without losing the rest.",
 pages=[
  P("Building by prepending", "push makes a node on the heap and puts it in front of the old head.",
    r"""
    struct node { int val; struct node *next; };

    struct node *push(struct node *head, int v) {
        struct node *n = malloc(sizeof *n);
        n->val = v;
        n->next = head;
        return n;
    }

    int main(void) {
        struct node *head = NULL;
        head = push(head, 1);
        head = push(head, 2);
        printf("%d\n", head->val);
        return 0;
    }
    """, "What does printf show?", ["1", "2", "NULL"], 1,
    "Each push puts the new node in front, so the last value pushed is the head. The node is made with malloc, so it outlives push's frame; a node made as a local variable would vanish when push returned. push returns the new head, and the caller must store it.",
    {4: ["A new node on the heap. Only n, in push's frame, points at it.", "A second node."],
     6: ["The new node points at the old head (NULL for the first one).", "The new node points at the old head, the node holding 1."],
     12: "head takes the returned pointer."}),
  P("Walking the list", "Three nodes on the stack this time, linked by hand. p walks along them.",
    r"""
    struct node { int val; struct node *next; };

    int main(void) {
        struct node c = {3, NULL};
        struct node b = {2, &c};
        struct node a = {1, &b};
        int sum = 0;
        for (struct node *p = &a; p != NULL; p = p->next) {
            sum += p->val;
        }
        printf("%d\n", sum);
        return 0;
    }
    """, "What does printf show?", ["1", "3", "6"], 2,
    "The loop starts at the first node and moves p to p->next each time, until it reaches the NULL at the end. This for loop is the standard way to walk a list. A list does not have to be on the heap: here all three nodes are locals in main.",
    {8: ["p starts at a.", "p moves to the next node.", "p moves to the next node.", "p->next was NULL, so the loop stops."]}),
  P("Freeing a list", "Each node is freed in turn. Why save next first?",
    r"""
    struct node { int val; struct node *next; };

    int main(void) {
        struct node *head = NULL;
        for (int i = 3; i > 0; i--) {
            struct node *n = malloc(sizeof *n);
            n->val = i;
            n->next = head;
            head = n;
        }
        while (head != NULL) {
            struct node *next = head->next;
            free(head);
            head = next;
        }
        printf("%s\n", head == NULL ? "empty" : "not empty");
        return 0;
    }
    """, "Why does line 12 read head->next before free(head)?", ["After free(head), reading head->next is not allowed", "free also frees the next node", "It only makes the loop faster"], 0,
    "Once a node is freed, its memory is no longer yours, so head->next can't be read after free. Saving it first keeps the rest of the list reachable. If you free first and read after, it might seem to work, which is what makes use-after-free bugs so nasty.",
    {12: "Save the rest of the list before this node goes.", 13: "The node is freed. next still reaches the rest."}, chk="none"),
 ]),

dict(id="funcptrs", t="Function pointers", notes=["C - Function Pointers"],
 blurb="A function has an address too. Store it in a variable, pass it to another function, or keep a table of them.",
 pages=[
  P("Passing a function", "apply gets a function and calls it.",
    r"""
    int twice(int n) {
        return n * 2;
    }

    int apply(int (*f)(int), int x) {
        return f(x);
    }

    int main(void) {
        int (*op)(int) = twice;
        printf("%d\n", apply(op, 5));
        return 0;
    }
    """, "What does printf show?", ["5", "10", "25"], 1,
    "int (*op)(int) reads as: op is a pointer to a function that takes an int and returns an int. The function's name on its own gives its address. apply calls whatever it was given: this is how C does callbacks.",
    {10: "op holds the address of twice.", 6: "f(x) calls the function f points at: twice."}),
  P("qsort takes a compare function", "The C library's qsort sorts any array, if you tell it how to compare two items.",
    r"""
    int cmp(const void *a, const void *b) {
        int x = *(const int *)a;
        int y = *(const int *)b;
        return (x > y) - (x < y);
    }

    int main(void) {
        int nums[4] = {3, 1, 4, 2};
        qsort(nums, 4, sizeof nums[0], cmp);
        printf("%d %d %d %d\n", nums[0], nums[1], nums[2], nums[3]);
        return 0;
    }
    """, "What does printf show?", ["3 1 4 2", "1 2 3 4", "4 3 2 1"], 1,
    "qsort knows nothing about ints. It gets void pointers to two items and asks cmp for a negative, zero or positive answer. cmp runs many times inside qsort; the debugger steps over library code, so those calls are not shown. (x > y) - (x < y) avoids the overflow that x - y can cause.",
    {9: "qsort calls cmp many times while it sorts. Those calls happen inside the library."}),
  P("A table of functions", "An array of function pointers picks the operation by index.",
    r"""
    int add(int a, int b) {
        return a + b;
    }

    int sub(int a, int b) {
        return a - b;
    }

    int main(void) {
        int (*ops[2])(int, int) = {add, sub};
        printf("%d\n", ops[1](10, 3));
        return 0;
    }
    """, "What does printf show?", ["13", "7", "-7"], 1,
    "ops is an array of two function pointers. ops[1] is sub, so ops[1](10, 3) calls sub(10, 3). Tables like this replace a long switch, for example in a command dispatcher or a state machine.",
    {10: "ops holds the addresses of add and sub."}),
 ]),

dict(id="types", t="Types and the functions that work on them", notes=["C - Types and Their Operations"],
 blurb="C has no methods. Instead, a type comes with functions that take it, often as a pointer. This is how C does what Python and Go do with methods.",
 new=True,
 pages=[
  P("A struct and its functions", "In Python you would write s.push(1). In C, the object is the first argument.",
    r"""
    typedef struct {
        int items[4];
        int top;
    } Stack;

    void push(Stack *s, int v) {
        s->items[s->top++] = v;
    }

    int pop(Stack *s) {
        return s->items[--s->top];
    }

    int main(void) {
        Stack s = {.top = 0};
        push(&s, 1);
        push(&s, 2);
        printf("%d\n", pop(&s));
        return 0;
    }
    """, "What does printf show?", ["1", "2", "0"], 1,
    "push(&s, 1) is C's version of s.push(1): the function gets a pointer to the struct it works on. Python passes self, and Go passes the receiver, in exactly the same way. Name the functions after the type (stack_push, stack_pop) in real code: C has one global namespace for functions.",
    {15: "{.top = 0} names the field. Fields not named are set to zero.", 7: ["Stores 1 at items[0], then moves top to 1.", "Stores 2 at items[1], then moves top to 2."],
     11: "Moves top back to 1, then reads items[1]."}),
  P("Function pointers as methods", "Put a function pointer in the struct, and each value carries its own behaviour.",
    r"""
    typedef struct Shape Shape;
    struct Shape {
        double w, h;
        double (*area)(const Shape *);
    };

    double rect_area(const Shape *s) {
        return s->w * s->h;
    }

    double tri_area(const Shape *s) {
        return s->w * s->h / 2;
    }

    int main(void) {
        Shape r = {2, 3, rect_area};
        Shape t = {2, 3, tri_area};
        printf("%.1f %.1f\n", r.area(&r), t.area(&t));
        return 0;
    }
    """, "What does printf show?", ["6.0 6.0", "6.0 3.0", "3.0 3.0"], 1,
    "r.area and t.area call different functions, chosen when each value was made. This is the idea behind methods and interfaces in other languages: Go's interfaces and C++ virtual functions are built from tables of function pointers like this.",
    {16: "r's area field holds rect_area.", 17: "t's area field holds tri_area."}),
  P("ctype.h: one char at a time", "toupper and isdigit take an int, one character at a time.",
    r"""
    int main(void) {
        char s[] = "Hi 5";
        for (int i = 0; s[i] != '\0'; i++) {
            s[i] = toupper((unsigned char)s[i]);
        }
        printf("%s %d\n", s, isdigit('5') != 0);
        return 0;
    }
    """, "What does printf show?", ["HI 5 1", "Hi 5 1", "HI 5 0"], 0,
    "C strings have no .upper() method. You loop over the chars and call toupper on each; characters that are not letters come back unchanged. isdigit returns non-zero for true, not always 1, so compare with != 0. The cast to unsigned char avoids undefined behaviour for bytes above 127.",
    {4: "toupper returns the upper-case version, or the same char if it is not a letter."}),
  P("string.h does not grow your buffer", "strcat appends in place. The buffer must already be big enough.",
    r"""
    int main(void) {
        char buf[16] = "Hello";
        strcat(buf, ", C");
        printf("%s %zu\n", buf, strlen(buf));
        return 0;
    }
    """, "What does printf show?", ["Hello, C 8", "Hello 5", "Hello, C 16"], 0,
    "strcat finds the '\\0' at the end of buf and copies \", C\" there. It never checks the size: if buf had been char[6], it would write past the end. Python's str methods return a new string; C's string functions change the buffer you give them.",
    {3: "\", C\" is copied after \"Hello\", in buf's own memory."}),
 ]),

dict(id="enums", t="Enums, bit flags and unions", notes=["C - Enums, Unions and Bit Flags"],
 blurb="An enum is a set of named ints. Bit flags pack yes/no options into one int. A union stores different types in one spot.",
 pages=[
  P("An enum is an int", "The diagram shows the name; the value is a plain int.",
    r"""
    enum color { RED, GREEN, BLUE };

    int main(void) {
        enum color c = BLUE;
        printf("%d\n", c + 1);
        return 0;
    }
    """, "What does printf show?", ["BLUE1", "3", "A compile error"], 1,
    "Enum constants count up from 0: RED is 0, GREEN 1, BLUE 2. An enum value is an int, so arithmetic works, and C will not stop you from storing 42 in an enum color. The debugger knows the names, which is why the diagram shows BLUE.",
    {4: "c holds 2. The debugger shows it as BLUE."}),
  P("Bit flags", "Each flag is one bit. | sets bits, & tests them, & ~ clears them.",
    r"""
    enum { READ = 1, WRITE = 2, EXEC = 4 };

    int main(void) {
        int perms = READ | EXEC;
        perms &= ~EXEC;
        printf("%d %d\n", perms, (perms & WRITE) != 0);
        return 0;
    }
    """, "What does printf show?", ["5 0", "1 0", "1 1"], 1,
    "READ | EXEC is binary 101, 5. ~EXEC is every bit except bit 2, so &= ~EXEC clears EXEC and leaves 1. perms & WRITE tests bit 1: it is not set. File permissions and many API options work this way.",
    {4: "001 | 100 = 101, which is 5.", 5: "Clears the EXEC bit: 101 becomes 001."}),
  P("A union shares one spot", "i and f share the same 4 bytes.",
    r"""
    union value {
        int i;
        float f;
    };

    int main(void) {
        union value v;
        v.f = 1.0f;
        printf("%x\n", v.i);
        return 0;
    }
    """, "What does printf show?", ["1", "3f800000", "0"], 1,
    "A union is as big as its largest member, and all members start at the same address. Writing f and reading i shows the raw bits of the float 1.0, which is 3f800000 in hex. Real code usually pairs a union with an enum tag that says which member is in use.",
    {8: "Writing f also changes what i reads: they are the same bytes."}),
  P("switch on an enum", "A switch with a default case.",
    r"""
    enum state { IDLE, RUNNING, DONE };

    const char *name(enum state s) {
        switch (s) {
        case IDLE: return "idle";
        case RUNNING: return "running";
        default: return "other";
        }
    }

    int main(void) {
        printf("%s\n", name(DONE));
        return 0;
    }
    """, "What does printf show?", ["done", "other", "2"], 1,
    "DONE has no case, so the switch jumps to default. Leave out default and gcc -Wall warns when a switch on an enum misses a value, which helps when you add a new state later.",
    {7: "No case for DONE, so default runs."}),
 ]),

dict(id="errors", t="Error handling", notes=["C - Error Handling"],
 blurb="C has no exceptions. Functions report failure in their return value, and errno says why.",
 pages=[
  P("fopen returns NULL", "Opening a file that does not exist.",
    r"""
    int main(void) {
        FILE *f = fopen("missing.txt", "r");
        if (f == NULL) {
            printf("error: %s\n", strerror(errno));
            return 1;
        }
        fclose(f);
        return 0;
    }
    """, "What does printf show?", ["error: No such file or directory", "error: 0", "Segmentation fault (the program crashed)"], 0,
    "fopen returns NULL when it fails and sets errno to a code that says why. strerror turns the code into text. Check the return value of every call that can fail; C will not stop you from using the NULL. A non-zero return from main tells the shell the program failed.",
    {2: "fopen failed: f is NULL and errno says why.", 5: "Returning 1 from main reports failure to the shell."}),
  P("strtol tells you where it stopped", "Parse a number, and see what was left over.",
    r"""
    int main(void) {
        char *end;
        long n = strtol("42abc", &end, 10);
        printf("%ld [%s]\n", n, end);
        return 0;
    }
    """, "What does printf show?", ["42 []", "42 [abc]", "0 [42abc]"], 1,
    "strtol reads as many digits as it can and sets end to the first char it did not use. If *end is not '\\0', there was junk after the number. atoi, on the next page, can't tell you that.",
    {3: "end now points at the 'a', the first char strtol did not use."}),
  P("atoi can't report errors", "atoi has no way to say 'this was not a number'.",
    r"""
    int main(void) {
        printf("%d %d\n", atoi("12"), atoi("abc"));
        return 0;
    }
    """, "What does printf show?", ["12 0", "12 -1", "12, then a crash"], 0,
    "atoi(\"abc\") returns 0, which looks the same as atoi(\"0\"). Use strtol for anything that comes from a user or a file.",
    {}),
  P("goto cleanup", "One exit path that frees everything, whatever failed.",
    r"""
    int main(void) {
        int ok = 0;
        char *a = malloc(8);
        char *b = NULL;
        if (a == NULL) goto out;
        b = malloc(8);
        if (b == NULL) goto out;
        ok = 1;
    out:
        free(b);
        free(a);
        printf("ok=%d\n", ok);
        return 0;
    }
    """, "What does printf show?", ["ok=0", "ok=1", "A double free"], 1,
    "Every path, success or failure, ends at out:, which frees what was allocated. free(NULL) does nothing, so freeing b is safe even if it was never allocated. This is one of the few common uses of goto in C, and the Linux kernel uses it everywhere.",
    {10: "free(b) is safe even when b is NULL.", 12: "Both blocks are freed on every path."}),
 ]),

dict(id="files", t="File handling", notes=["C - File Handling"],
 blurb="fopen, fprintf, fgets and fclose. Each page runs in its own temporary folder, so the files are real.",
 pages=[
  P("w truncates", "The same file is opened for writing twice.",
    r"""
    int main(void) {
        FILE *f = fopen("log.txt", "w");
        fprintf(f, "one\n");
        fclose(f);
        f = fopen("log.txt", "w");
        fprintf(f, "two\n");
        fclose(f);
        char line[16];
        f = fopen("log.txt", "r");
        while (fgets(line, sizeof line, f)) {
            printf("%s", line);
        }
        fclose(f);
        return 0;
    }
    """, "What is printed?", ["one", "two", "one / two"], 1,
    "Mode \"w\" empties the file when it opens it, so the second open wipes \"one\". Use \"a\" to append. fgets returns NULL at the end of the file, which ends the loop.",
    {5: "\"w\" empties the file again.", 10: "fgets reads one line, newline included, or returns NULL at the end."}, chk="all"),
  P("fgets keeps the newline", "Count the characters that fgets read.",
    r"""
    int main(void) {
        FILE *f = fopen("name.txt", "w");
        fputs("Ada\n", f);
        fclose(f);
        char name[16];
        f = fopen("name.txt", "r");
        fgets(name, sizeof name, f);
        fclose(f);
        printf("%zu\n", strlen(name));
        name[strcspn(name, "\n")] = '\0';
        printf("%zu\n", strlen(name));
        return 0;
    }
    """, "What is printed, line by line?", ["3 / 3", "4 / 3", "16 / 3"], 1,
    "fgets keeps the '\\n' at the end of the line, so \"Ada\\n\" is 4 characters. strcspn finds the position of the first '\\n' (or the end), and writing '\\0' there trims it. Python's rstrip(\"\\n\") does the same job.",
    {7: "name holds \"Ada\\n\": the newline is kept.", 10: "Puts '\\0' where the newline was."}, chk="all"),
  P("Binary files: fwrite and fread", "Write the raw bytes of an int array, then read them back.",
    r"""
    int main(void) {
        int nums[3] = {1, 2, 3};
        FILE *f = fopen("nums.bin", "wb");
        fwrite(nums, sizeof nums[0], 3, f);
        fclose(f);
        int back[3] = {0};
        f = fopen("nums.bin", "rb");
        size_t n = fread(back, sizeof back[0], 3, f);
        fclose(f);
        printf("%zu %d\n", n, back[2]);
        return 0;
    }
    """, "What does printf show?", ["12 3", "3 3", "3 0"], 1,
    "fwrite copies the bytes of the array to the file: 12 bytes, no text. fread copies them back and returns how many items (not bytes) it read. Such a file is only readable by a program with the same int size and byte order, which is why text formats such as CSV and JSON exist.",
    {4: "The 12 raw bytes of nums go into the file.", 8: "fread returns the number of items read: 3."}),
 ]),

dict(id="gotchas", t="Macros and other gotchas", notes=["C - Undefined Behaviour and Gotchas"],
 blurb="Macros paste text, signed meets unsigned, and floats are not exact. Small surprises that cause real bugs.",
 pages=[
  P("Macros paste text", "SQUARE looks like a function. It is not.",
    r"""
    #define SQUARE(x) x * x

    int main(void) {
        printf("%d\n", SQUARE(1 + 2));
        return 0;
    }
    """, "What does printf show?", ["9", "5", "7"], 1,
    "The preprocessor pastes text before the compiler runs: SQUARE(1 + 2) becomes 1 + 2 * 1 + 2, which is 5. Put brackets around every parameter and the whole body: ((x) * (x)). Better still, use a static inline function, which checks types and evaluates its argument once.",
    {4: "The compiler sees 1 + 2 * 1 + 2."}),
  P("Signed meets unsigned", "Is -1 less than 1?",
    r"""
    int main(void) {
        int a = -1;
        unsigned int b = 1;
        if (a < b) {
            printf("less\n");
        } else {
            printf("not less\n");
        }
        return 0;
    }
    """, "What does the program print?", ["less", "not less", "A compile error"], 1,
    "When int meets unsigned int, the int is converted to unsigned. -1 becomes 4294967295, which is not less than 1. gcc -Wextra warns about the comparison. Keep sizes and counts in one type (often size_t), and be careful with size_t loop counters that go below zero.",
    {4: "a is converted to unsigned: 4294967295 < 1 is false."}),
  P("Division and % with negatives", "C rounds integer division towards zero.",
    r"""
    int main(void) {
        printf("%d %d\n", -7 / 2, -7 % 2);
        return 0;
    }
    """, "What does printf show?", ["-4 1", "-3 -1", "-3 1"], 1,
    "C truncates towards zero, so -7 / 2 is -3, and the remainder takes the sign of the left side: -1. Python rounds down instead, giving -4 and 1. Watch for this when you port code, or when you use % to wrap an index that can be negative.",
    {}),
  P("Floats are not exact", "0.1 + 0.2 == 0.3?",
    r"""
    int main(void) {
        double x = 0.1 + 0.2;
        printf("%d %.17g\n", x == 0.3, x);
        return 0;
    }
    """, "What does printf show?", ["1 0.3", "0 0.30000000000000004", "1 0.30000000000000004"], 1,
    "0.1 and 0.2 can't be stored exactly in binary, so the sum is a tiny bit off. It is the same in every language that uses IEEE 754 doubles, Python included. Compare with a tolerance: fabs(x - 0.3) < 1e-9. For money, count cents in an integer.",
    {2: "The stored value is very close to 0.3, but not exactly 0.3."}),
 ]),

dict(id="structures", t="Data structures in C", notes=["C - Stacks, Queues and Hash Tables"],
 blurb="A ring-buffer queue, a hash table with chaining and a binary search tree, built from arrays, structs and pointers.",
 pages=[
  P("A ring-buffer queue", "A queue of size 3 that drops the oldest item when full.",
    r"""
    #define CAP 3

    int main(void) {
        int q[CAP];
        int head = 0, count = 0;
        for (int v = 1; v <= 4; v++) {
            if (count == CAP) {
                head = (head + 1) % CAP;
                count--;
            }
            q[(head + count) % CAP] = v;
            count++;
        }
        printf("%d\n", q[head]);
        return 0;
    }
    """, "What does printf show?", ["1", "2", "4"], 1,
    "% CAP wraps the index round to the start, so the array is used as a circle. When v = 4 arrives the queue is full, so head moves on (dropping 1) and 4 goes into the slot 1 used. The oldest item left is 2. No item is ever moved, so each operation is O(1).",
    {8: "Full: drop the oldest by moving head on.", 11: ["Put 1 at slot 0.", "Put 2 at slot 1.", "Put 3 at slot 2.", "Wraps round: 4 goes into slot 0."]}),
  P("A hash table with chaining", "Keys go into one of 4 buckets by key % 4. Keys that land in the same bucket form a list.",
    r"""
    struct entry { int key; int val; struct entry *next; };

    int main(void) {
        struct entry *table[4] = {NULL};
        int keys[3] = {1, 5, 2};
        for (int i = 0; i < 3; i++) {
            struct entry *e = malloc(sizeof *e);
            *e = (struct entry){keys[i], keys[i] * 10, table[keys[i] % 4]};
            table[keys[i] % 4] = e;
        }
        printf("%d\n", table[1]->next->key);
        return 0;
    }
    """, "What does printf show?", ["5", "1", "2"], 1,
    "1 % 4 and 5 % 4 are both 1: a collision. Each new entry goes in front of its bucket's list, so bucket 1 holds 5, then 1. Lookup hashes the key, then walks that one short list. Python's dict uses a different scheme (open addressing), but the idea is the same.",
    {9: ["Key 1 goes into bucket 1.", "Key 5 also hashes to bucket 1: it goes in front of key 1.", "Key 2 goes into bucket 2."]}),
  P("A binary search tree", "insert walks down left or right, and makes a node where it finds NULL.",
    r"""
    struct tree { int val; struct tree *left, *right; };

    struct tree *insert(struct tree *t, int v) {
        if (t == NULL) {
            t = calloc(1, sizeof *t);
            t->val = v;
        } else if (v < t->val) {
            t->left = insert(t->left, v);
        } else {
            t->right = insert(t->right, v);
        }
        return t;
    }

    int main(void) {
        struct tree *root = NULL;
        root = insert(root, 5);
        root = insert(root, 3);
        root = insert(root, 8);
        printf("%d %d\n", root->left->val, root->right->val);
        return 0;
    }
    """, "What does printf show?", ["3 8", "8 3", "5 3"], 0,
    "Smaller values go left, others go right. insert returns the (maybe new) subtree, and each caller stores it back, so the new node gets linked to its parent. calloc zeroes the node, so both children start as NULL.",
    {5: "Found an empty spot: make a node here.", 8: "3 < 5: go down the left side.", 10: "8 >= 5: go down the right side."}),
 ]),
]
