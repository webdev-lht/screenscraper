import pyautogui
print("Move mouse over points… Ctrl+C to exit")

while True:
    print(pyautogui.position(), end="\r")
