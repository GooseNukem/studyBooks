/* Force-included before every lesson (gcc -include). It does three things:
   1. includes the usual headers, so snippets can skip their #include lines;
   2. records every malloc/calloc/realloc/free in tb_heap, so the tracer can draw the heap
      and tell live blocks from freed ones;
   3. makes stdout unbuffered, so each printf shows up on the step that ran it. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>

#define TB_MAX 64
struct tb_block { void *p; size_t n; int live; };
static struct tb_block tb_heap[TB_MAX] __attribute__((used));
static int tb_count __attribute__((used));

__attribute__((unused)) static void *tb_add(void *p, size_t n) {
    if (p && tb_count < TB_MAX) tb_heap[tb_count++] = (struct tb_block){p, n, 1};
    return p;
}
__attribute__((unused)) static void tb_drop(void *p) {
    for (int i = tb_count - 1; i >= 0; i--)
        if (tb_heap[i].p == p && tb_heap[i].live) { tb_heap[i].live = 0; return; }
}
__attribute__((unused)) static void *tb_malloc(size_t n) { return tb_add(malloc(n), n); }
__attribute__((unused)) static void *tb_calloc(size_t c, size_t n) { return tb_add(calloc(c, n), c * n); }
__attribute__((unused)) static void *tb_realloc(void *p, size_t n) {
    void *q = realloc(p, n);
    if (q) { tb_drop(p); tb_add(q, n); }
    return q;
}
__attribute__((unused)) static void tb_free(void *p) { tb_drop(p); free(p); }
__attribute__((constructor)) static void tb_init(void) { setvbuf(stdout, NULL, _IONBF, 0); }

#define malloc(n) tb_malloc(n)
#define calloc(c, n) tb_calloc(c, n)
#define realloc(p, n) tb_realloc(p, n)
#define free(p) tb_free(p)
