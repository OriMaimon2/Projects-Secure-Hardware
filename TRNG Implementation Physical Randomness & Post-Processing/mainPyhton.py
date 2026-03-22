import threading
import random

# Shared variable
shared_var = 0

# Parameters
steps = 1000
num_threads = 8

# Lock to simulate unsynchronized access
lock = threading.Lock()

# A list to store the random numbers
random_numbers = []


# Function executed by each thread
def race_condition_thread():
    global shared_var

    # Simulate multiple accesses to the shared variable
    for _ in range(1000):  # Adjust this for different workloads
        with lock:  # Critical section
            # Simulate modifying the shared variable
            local_copy = shared_var
            local_copy = (local_copy + random.randint(0, 1)) % 2
            shared_var = local_copy

            # Store the value of shared_var at each step in random_numbers
            random_numbers.append(shared_var)


# Main function to start multiple threads
def generate_random_numbers(count):
    global shared_var
    threads = []

    # Create and start multiple threads (e.g., 8 threads)
    for _ in range(count):
        thread = threading.Thread(target=race_condition_thread)
        threads.append(thread)
        thread.start()

    # Wait for all threads to finish
    for thread in threads:
        thread.join()

def post_processing(sequence):
    xor_sequence = []
    for b in range(0, len(sequence), 2):
        if b != (len(sequence)-1):  # So the len(sequence) isn't even.
            xor_sequence.append(sequence[b] ^ sequence[b+1])
        else:
            xor_sequence.append(sequence[b])

    return xor_sequence

# Run the random number generator
if __name__ == "__main__":

    # Generate random numbers
    generate_random_numbers(num_threads)

    # Print the generated random numbers sequence
    print(f"Generated random numbers: {random_numbers}")

    print(f"Generated random numbers: {post_processing(random_numbers)}")