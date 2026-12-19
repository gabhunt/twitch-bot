import tkinter as tk
from tkinter import ttk, messagebox
from app.ui import StreamMonitorApp

def main():
    root = tk.Tk()
    StreamMonitorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
