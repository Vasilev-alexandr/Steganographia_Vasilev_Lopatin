#include <stdio.h>

#define LIMIT 1500

#ifdef _MSC_VER
#define NOINLINE __declspec(noinline)
#else
#define NOINLINE __attribute__((noinline))
#endif

NOINLINE int primes(char *sieve, int limit)
{
    for (int i = 0; i <= limit; i++)
        sieve[i] = 1;
    sieve[0] = sieve[1] = 0;

    for (int p = 2; p * p <= limit; p++)
        if (sieve[p])
            for (int k = p * p; k <= limit; k += p)
                sieve[k] = 0;

    int count = 0;
    for (int i = 0; i <= limit; i++)
        if (sieve[i])
            count++;
    return count;
}

int main(void)
{
    static char sieve[LIMIT + 1];
    int count = primes(sieve, LIMIT);
    printf("primes: %d primes up to %d\n", count, LIMIT);
    return 0;
}
