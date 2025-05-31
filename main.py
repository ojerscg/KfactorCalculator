import math

import os

# Function to clear the console screen
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# Function to display the title page
def display_title():
    clear_screen()
    print("\n" + "=" * 50)
    print(" " * 10 + "SHEET METAL CALCULATOR")
    print(" " * 15 + "By Chase Ojers")
    print("=" * 50)
    print("\nWelcome to the Sheet Metal Calculator!")
    print("Calculate key parameters for sheet metal bending.")
    print("\n" + "-" * 50)
    input("Press Enter to start...")
    clear_screen()

# Function to display a decorative header
def print_header(title):
    print("\n" + "=" * 40)
    print(f"{title:^40}")
    print("=" * 40)

# Main loop
display_title()  # Show title page once at the start
while True:
    clear_screen()
    print_header("Input Parameters")
    print("Please enter the following values:")
    print("-" * 40)
    try:
        T = float(input("Material Thickness (T): "))
        R = float(input("Inside Radius (R): "))
        A = float(input("Angle (A): "))
    except ValueError:
        print("\nError: Please enter valid numeric values.")
        input("\nPress Enter to try again...")
        continue

    # Check if angle exceeds 360 degrees
    if A > 360:
        print("\n" + "!" * 40)
        print("Error: Angle exceeds 360 degrees. Exiting.")
        print("!" * 40)
        input("\nPress Enter to exit...")
        break

    # Perform calculations
    S = R + T
    F = math.tan(math.radians(A / 2))  # Convert A/2 to radians for tangent
    L = 0.35 * T
    if T > 0.059:
        L = 0.45 * T
    J = 2 * S * F - A * 0.0174533 * (R + L)
    K = T * F
    D = F * S - S
    if D < 0.001:
        D = 0

    # Round results to 3 decimal places
    J = round(J, 3)
    K = round(K, 3)
    D = round(D, 3)

    # Display results with formatted output
    print_header("Calculation Results")
    if R > 0.25:
        C = A * 0.0027777777777778
        D = (R + (T / 2)) * (2 * math.pi) * C
        D = round(D, 3)
        print(f"{'Parameter':<15} {'Value':>10}")
        print("-" * 25)
        print(f"{'D':<15} {D:>10.3f}")
        print(f"{'T':<15} {T:>10.3f}")
        print(f"{'R':<15} {R:>10.3f}")
    else:
        print(f"{'Parameter':<15} {'Value':>10}")
        print("-" * 25)
        print(f"{'K':<15} {J:>10.3f}")
        print(f"{'Z':<15} {K:>10.3f}")
        print(f"{'S':<15} {D:>10.3f}")

    print("\n" + "-" * 40)
    input("Press Enter to perform another calculation...")