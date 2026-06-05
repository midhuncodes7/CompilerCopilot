/**
 * Sample program for testing Compiler Copilot
 * This program demonstrates various scenarios for debugging and analysis
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Function with potential buffer overflow
void unsafe_copy(char *dest, const char *src) {
    // No bounds checking - potential vulnerability
    strcpy(dest, src);
}

// Function with optimization opportunities
int calculate_sum(int *arr, int size) {
    int sum = 0;
    for (int i = 0; i < size; i++) {
        sum += arr[i];
    }
    return sum;
}

// Function that might cause segfault
void process_data(int *data, int size) {
    // Intentional bug: accessing beyond array bounds
    for (int i = 0; i <= size; i++) {  // Should be i < size
        printf("data[%d] = %d\n", i, data[i]);
    }
}

// Function with memory leak
char* create_string(const char *input) {
    char *result = malloc(strlen(input) + 1);
    strcpy(result, input);
    return result;
    // Caller must free this memory
}

// Recursive function for testing backtrace
int fibonacci(int n) {
    if (n <= 1) return n;
    return fibonacci(n - 1) + fibonacci(n - 2);
}

// Function with divide by zero potential
int divide(int a, int b) {
    return a / b;  // No check for b == 0
}

int main(int argc, char *argv[]) {
    printf("Compiler Copilot Sample Program\n");
    printf("================================\n\n");

    // Test 1: Array operations
    int numbers[] = {1, 2, 3, 4, 5};
    int sum = calculate_sum(numbers, 5);
    printf("Sum of array: %d\n", sum);

    // Test 2: String operations
    char buffer[10];
    const char *long_string = "This is a very long string that will overflow";
    // Uncomment to test buffer overflow:
    // unsafe_copy(buffer, long_string);

    // Test 3: Memory allocation
    char *str = create_string("Hello, World!");
    printf("Created string: %s\n", str);
    // Memory leak if we don't free
    free(str);

    // Test 4: Recursive function
    int fib_result = fibonacci(10);
    printf("Fibonacci(10) = %d\n", fib_result);

    // Test 5: Potential crash
    // Uncomment to test segfault:
    // process_data(numbers, 5);

    // Test 6: Division by zero
    // Uncomment to test:
    // int result = divide(10, 0);

    printf("\nProgram completed successfully\n");
    return 0;
}

// Made with Bob
