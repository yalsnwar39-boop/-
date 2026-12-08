"""Robot maze simulation using Breadth-First Search (BFS)."""
import tkinter as tk
from tkinter import messagebox
from collections import deque
import random

ROWS = 12
COLS = 12
CELL = 38
START = (10, 1)
GOAL = (1, 10)


def find_path(rows, cols, start, goal, walls):
    """Return the shortest 4-directional path with BFS, or an empty list."""
    queue = deque([start])
    previous = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = previous[current]
            return list(reversed(path))
        r, c = current
        for neighbor in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            nr, nc = neighbor
            if (0 <= nr < rows and 0 <= nc < cols and neighbor not in walls
                    and neighbor not in previous):
                previous[neighbor] = current
                queue.append(neighbor)
    return []


class MazeRobotApp:
    def __init__(self, root):
        self.root = root
        root.title("محاكاة حركة الروبوت داخل متاهة")
        root.geometry("650x650")
        root.resizable(False, False)
        root.configure(bg="#f3f6fb")
        self.walls = set()
        self.path = []
        self.robot_position = START
        self.animation_id = None

        tk.Label(root, text="محاكاة الروبوت داخل المتاهة", font=("Arial", 21, "bold"),
                 bg="#f3f6fb", fg="#183153").pack(pady=(14, 4))
        tk.Label(root, text="انقر على الخلايا لإضافة أو إزالة جدران، ثم ابحث عن المسار",
                 font=("Arial", 10), bg="#f3f6fb", fg="#53657d").pack(pady=(0, 8))

        controls = tk.Frame(root, bg="#f3f6fb")
        controls.pack(pady=4)
        tk.Button(controls, text="إيجاد المسار وتشغيل الروبوت", command=self.solve,
                  font=("Arial", 10, "bold"), bg="#2563eb", fg="white", relief="flat",
                  padx=11, pady=7).pack(side="left", padx=4)
        tk.Button(controls, text="متاهة تجريبية", command=self.demo_maze,
                  font=("Arial", 10), bg="#e2e8f0", fg="#183153", relief="flat",
                  padx=11, pady=7).pack(side="left", padx=4)
        tk.Button(controls, text="مسح الجدران", command=self.clear_walls,
                  font=("Arial", 10), bg="#fee2e2", fg="#b91c1c", relief="flat",
                  padx=11, pady=7).pack(side="left", padx=4)

        self.canvas = tk.Canvas(root, width=COLS*CELL, height=ROWS*CELL,
                                bg="white", highlightthickness=1, highlightbackground="#cbd5e1")
        self.canvas.pack(pady=8)
        self.canvas.bind("<Button-1>", self.toggle_wall)
        self.status = tk.Label(root, text="الأخضر: بداية | الأحمر: الهدف | الأزرق: الروبوت",
                               font=("Arial", 10), bg="#f3f6fb", fg="#53657d")
        self.status.pack(pady=(2, 10))
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c*CELL, r*CELL
                x2, y2 = x1+CELL, y1+CELL
                cell = (r, c)
                fill = "#334155" if cell in self.walls else "white"
                if cell == START:
                    fill = "#22c55e"
                elif cell == GOAL:
                    fill = "#ef4444"
                elif cell in self.path:
                    fill = "#bfdbfe"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#cbd5e1")
                if cell == START:
                    self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="ب", font=("Arial", 11, "bold"), fill="white")
                elif cell == GOAL:
                    self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="هـ", font=("Arial", 11, "bold"), fill="white")
        rr, cc = self.robot_position
        x, y = cc*CELL + CELL//2, rr*CELL + CELL//2
        self.canvas.create_oval(x-12, y-12, x+12, y+12, fill="#2563eb", outline="white", width=2)

    def toggle_wall(self, event):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        cell = (event.y // CELL, event.x // CELL)
        if cell in (START, GOAL):
            return
        self.path = []
        if cell in self.walls:
            self.walls.remove(cell)
        else:
            self.walls.add(cell)
        self.robot_position = START
        self.status.configure(text=f"عدد الجدران: {len(self.walls)} | انقر خلية لتبديلها")
        self.draw_grid()

    def solve(self):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        self.path = find_path(ROWS, COLS, START, GOAL, self.walls)
        self.robot_position = START
        if not self.path:
            self.status.configure(text="لم يوجد مسار؛ أزل بعض الجدران وحاول مرة أخرى")
            self.draw_grid()
            return
        self.status.configure(text=f"وجد BFS مساراً بطول {len(self.path)-1} خطوة")
        self.path_index = 0
        self.draw_grid()
        self.animation_id = self.root.after(250, self.animate_step)

    def animate_step(self):
        if self.path_index >= len(self.path):
            self.animation_id = None
            self.status.configure(text=f"وصل الروبوت إلى الهدف! عدد الخطوات: {len(self.path)-1}")
            return
        self.robot_position = self.path[self.path_index]
        self.path_index += 1
        self.draw_grid()
        self.animation_id = self.root.after(250, self.animate_step)

    def clear_walls(self):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        self.walls.clear()
        self.path = []
        self.robot_position = START
        self.status.configure(text="تم مسح الجدران؛ يمكنك بناء متاهة جديدة")
        self.draw_grid()

    def demo_maze(self):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        rng = random.Random(11)
        candidates = [(r, c) for r in range(ROWS) for c in range(COLS)
                      if (r, c) not in (START, GOAL)]
        self.walls = set(rng.sample(candidates, 30))
        # Keep the sample maze solvable by removing walls until BFS finds a route.
        while not find_path(ROWS, COLS, START, GOAL, self.walls):
            self.walls.remove(rng.choice(tuple(self.walls)))
        self.path = []
        self.robot_position = START
        self.status.configure(text="تم إنشاء متاهة تجريبية قابلة للحل")
        self.draw_grid()


if __name__ == "__main__":
    app_root = tk.Tk()
    MazeRobotApp(app_root)
    app_root.mainloop()
