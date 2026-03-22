#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Shared variable
int shared_var = 0;

// Parameters
int steps = 1000;
int num_threads = 8;

// Lock to simulate unsynchronized access
pthread_mutex_t lock;

// Array to store random numbers
int random_numbers[8000];  // Assuming steps * num_threads as the size
int random_index = 0;

// Function executed by each thread
void* race_condition_thread(void* arg) {
    for (int i = 0; i < steps; ++i) {
        pthread_mutex_lock(&lock);  // Critical section start

        // Simulate modifying the shared variable
        int local_copy = shared_var;
        local_copy = (local_copy + rand() % 2) % 2;  // Random number 0 or 1
        shared_var = local_copy;

        // Store the value of shared_var in random_numbers
        random_numbers[random_index++] = shared_var;

        pthread_mutex_unlock(&lock);  // Critical section end
    }
    return NULL;
}

// Post processing function (XOR pairs)
void post_processing(int sequence[], int size, int xor_sequence[]) {
    int j = 0;
    for (int i = 0; i < size; i += 2) {
        if (i != size - 1) {
            xor_sequence[j++] = sequence[i] ^ sequence[i + 1];
        } else {
            xor_sequence[j++] = sequence[i];
        }
    }
}

// Main function to start multiple threads
void generate_random_numbers(int count) {
    pthread_t threads[count];
    random_index = 0;  // Reset the index for storing random numbers

    // Create and start multiple threads
    for (int i = 0; i < count; ++i) {
        pthread_create(&threads[i], NULL, race_condition_thread, NULL);
    }

    // Wait for all threads to finish
    for (int i = 0; i < count; ++i) {
        pthread_join(threads[i], NULL);
    }
}

int main() {
    // Initialize random number generator
    srand(time(NULL));

    // Initialize the mutex
    pthread_mutex_init(&lock, NULL);

    // Generate random numbers
    generate_random_numbers(num_threads);

    // Print the generated random numbers
    printf("Generated random numbers: \n");
    for (int i = 0; i < random_index; i++) {
        printf("%d ", random_numbers[i]);
    }
    printf("\n");

    // Post processing (XOR pairs)
    int xor_sequence[random_index / 2 + 1];  // Result of XOR processing
    post_processing(random_numbers, random_index, xor_sequence);

    // Print XORed sequence
    printf("Post-processed XOR sequence: \n");
    for (int i = 0; i < (random_index / 2 + 1); i++) {
        printf("%d ", xor_sequence[i]);
    }
    printf("\n");

    // Destroy the mutex
    pthread_mutex_destroy(&lock);

    return 0;
}
