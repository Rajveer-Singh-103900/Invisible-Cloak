import cv2 # pyright: ignore[reportMissingImports]
import numpy as np # pyright: ignore[reportMissingImports]
import time

def setup_camera():
    """
    Attempts to initialize the camera. 
    On MacBooks, the index can sometimes be 0, 1, or 2.
    """
    camera_index = 0
    while True:
        cap = cv2.VideoCapture(camera_index)
        if cap.isOpened():
            # Mac Webcams are high res; setting to 640x480 prevents lag
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print(f"Camera initialized using index {camera_index}.")
            return cap
        
        print(f"Error: Could not open camera with index {camera_index}.")
        prompt = input("Enter a new camera index (e.g., 1, 2) or 'q' to quit: ")
        if prompt.lower() == 'q':
            print("Exiting program.")
            exit()
        try:
            camera_index = int(prompt)
        except ValueError:
            print("Invalid input. Please enter a number or 'q'.")

def get_color_settings():
    """Prompts the user to select the cloak color and returns the HSV ranges."""
    while True:
        print("\n--- Choose your Cloak Color ---")
        print("'r' - Red (Bright Red Cloth)")
        print("'b' - Blue (Bright Blue Cloth)")
        print("'h' - Your Hoodie (Dark Brown/Grey)")
        print("'q' - Quit Program") # Added Quit option here
        color_choice = input("Enter choice: ").lower()
        
        if color_choice == 'q':
            print("Exiting program.")
            exit()
        elif color_choice == 'r':
            print("Selected Red Cloak.")
            return {
                'name': 'Red',
                'mask1_low': np.array([0, 120, 70]),   
                'mask1_high': np.array([10, 255, 255]),
                'mask2_low': np.array([170, 120, 70]), 
                'mask2_high': np.array([180, 255, 255])
            }
        elif color_choice == 'b':
            print("Selected Blue Cloak.")
            return {
                'name': 'Blue',
                'mask1_low': np.array([90, 100, 100]), 
                'mask1_high': np.array([130, 255, 255]),
                'mask2_low': None, 
                'mask2_high': None
            }
        elif color_choice == 'h':
            print("Selected Custom Hoodie Mode.")
            # Tuned for Dark Brown/Taupe Hoodie
            return {
                'name': 'My Hoodie',
                'mask1_low': np.array([5, 20, 30]), 
                'mask1_high': np.array([25, 140, 160]),
                'mask2_low': None, 
                'mask2_high': None
            }
        else:
            print("Invalid choice. Please enter 'r', 'b', 'h', or 'q'.")

# --- MAIN EXECUTION ---

# 1. Setup Camera and Color
cap = setup_camera()
color_data = get_color_settings()

# 2. Capture Background
print("\n--- STAND STILL! Capturing background in 3 seconds... ---")
print("Do not stand in front of the camera yet!")
time.sleep(3) 

background = 0
for i in range(30):
    ret, background = cap.read()

if not ret:
    print("Failed to capture background. Exiting.")
    cap.release()
    exit()

background = np.flip(background, axis=1)
print(f"Background captured. Wear your **{color_data['name']}** and step in!")

# Fix for Mac Retina Display (Makes window resizable)
cv2.namedWindow("Invisible Cloak - Press 'q' to Quit", cv2.WINDOW_NORMAL)

# 3. Main Loop
while cap.isOpened():
    ret, img = cap.read()
    if not ret:
        break

    img = np.flip(img, axis=1) 

    # Convert to HSV color space
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Generate masks based on color settings
    mask1 = cv2.inRange(hsv, color_data['mask1_low'], color_data['mask1_high'])
    
    if color_data['mask2_low'] is not None:
        mask2 = cv2.inRange(hsv, color_data['mask2_low'], color_data['mask2_high'])
        mask = mask1 + mask2
    else:
        mask = mask1 

    # Refine the mask (Noise Removal)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.dilate(mask, kernel, iterations=1) 

    # Create inverse mask for the visible parts
    mask_inverse = cv2.bitwise_not(mask)

    # Segment the actual frame (Everything EXCEPT the cloak)
    foreground = cv2.bitwise_and(img, img, mask=mask_inverse)

    # Segment the background (ONLY where the cloak is)
    invisible_area = cv2.bitwise_and(background, background, mask=mask)

    # Combine them
    final_output = cv2.add(foreground, invisible_area)

    # UI Text
    cv2.putText(final_output, "Invisible Cloak Project", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(final_output, "Press 'q' to Quit", (10, 450), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2) # Added specific Quit text at bottom
    cv2.putText(final_output, f"Mode: {color_data['name']}", (10, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

    cv2.imshow("Invisible Cloak - Press 'q' to Quit", final_output)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Program ended successfully.")