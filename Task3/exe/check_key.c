#include <stdio.h>

#ifdef _MSC_VER
#define NOINLINE __declspec(noinline)
#else
#define NOINLINE __attribute__((noinline))
#endif

NOINLINE int check_key(const char *key)
{
    int parts = 1;
    for (const char *p = key; *p; p++)
        if (*p == '-')
            parts++;
    if (parts != 4)
        return 0;

    unsigned total = 0;
    for (const char *p = key; *p; p++)
        if (*p != '-')
            total = (total * 31 + (unsigned char)*p) % 65521;

    return total % 7 == 3;
}

int main(void)
{
    const char *key = "ABCD-1234-EFGH-5678";
    printf("check_key: %s\n", check_key(key) ? "valid" : "invalid");
    return 0;
}
