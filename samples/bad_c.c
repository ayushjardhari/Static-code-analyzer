/* bad_c.c — sample file that triggers multiple C analysis rules */
#include <stdio.h>
#include <string.h>

/* C006: global variable */
int globalCounter = 0;

/* C001: not snake_case */
int AddNumbers(int a, int b) {
    return a + b;
}

/* C002: too many parameters */
int processData(int a, int b, int c, int d, int e, int f, int g) {
    return a + b + c + d + e + f + g;
}

/* C003: dangerous functions */
void readInput() {
    char buf[100];
    gets(buf);           /* C003: gets */
    strcpy(buf, "hi");   /* C003: strcpy */
    sprintf(buf, "%d", 42);  /* C003: sprintf */
}

/* C007: magic numbers */
int calculate(int x) {
    return x * 1024 + 255;  /* C007 */
}

/* C010: switch without default */
void handleCode(int code) {
    switch (code) {
        case 1:
            printf("one\n");
            break;
        case 2:
            printf("two\n");
            break;
        /* no default! */
    }
}

/* C004: missing return (non-void) */
int missingReturn(int x) {
    if (x > 0) {
        int result = x * 2;
    }
    /* no return! */
}

/* C005: empty if body */
void emptyBody(int x) {
    if (x > 0) {
    }
}

/* C008: deep nesting */
void deeplyNested(int a, int b, int c, int d) {
    if (a) {
        if (b) {
            if (c) {
                if (d) {          /* depth 4 */
                    printf("deep\n");
                }
            }
        }
    }
}

int main() {
    readInput();
    calculate(5);
    handleCode(1);
    missingReturn(3);
    emptyBody(1);
    deeplyNested(1, 1, 1, 1);
    return 0;
}
