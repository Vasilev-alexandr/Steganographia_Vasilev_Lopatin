#include <stdio.h>

#define N 60

#ifdef _MSC_VER
#define NOINLINE __declspec(noinline)
#else
#define NOINLINE __attribute__((noinline))
#endif

NOINLINE void bubble_sort(int *a, int n)
{
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n - 1 - i; j++)
            if (a[j] > a[j + 1]) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
            }
}

int main(void)
{
    int a[N];
    for (int i = 0; i < N; i++)
        a[i] = (i * 37 + 11) % 101;

    bubble_sort(a, N);

    printf("bubble_sort: first=%d last=%d\n", a[0], a[N - 1]);
    return 0;
}
