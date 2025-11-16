import tkinter as tk
from tkinter import ttk
from Train_Fn import recommend, data

VIDEOS_PER_LOAD = 30  # số video hiển thị trước khi scroll

class YouTubeStyleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 YouTube Video Recommender")
        self.root.geometry("1000x600")
        self.root.config(bg="#1e1e1e")

        # --- LEFT FRAME: DANH SÁCH VIDEO ---
        self.left_frame = tk.Frame(root, bg="#252526", width=300)
        self.left_frame.pack(side="left", fill="y")

        tk.Label(self.left_frame, text="📺 Danh sách video", fg="white", bg="#252526",
                 font=("Arial", 13, "bold")).pack(pady=5)

        self.canvas = tk.Canvas(self.left_frame, bg="#252526", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.left_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#252526")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0,0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.video_buttons = []
        self.loaded_count = 0
        self.load_more_videos()

        # bind scroll để load thêm video
        self.canvas.bind("<MouseWheel>", self.on_scroll)
        self.canvas.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # --- RIGHT FRAME: VIDEO CHÍNH + GỢI Ý ---
        self.right_frame = tk.Frame(root, bg="#1e1e1e")
        self.right_frame.pack(side="right", fill="both", expand=True)

        self.title_label = tk.Label(self.right_frame, text="Chọn 1 video để xem gợi ý 🎯", fg="white",
                                    bg="#1e1e1e", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=10)

        self.info_label = tk.Label(self.right_frame, text="", fg="#cccccc", bg="#1e1e1e",
                                   font=("Arial", 12), justify="left")
        self.info_label.pack(pady=5, padx=10, anchor="w")

        self.suggest_frame = tk.Frame(self.right_frame, bg="#1e1e1e")
        self.suggest_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def load_more_videos(self):
        next_count = min(self.loaded_count + VIDEOS_PER_LOAD, len(data))
        for i in range(self.loaded_count, next_count):
            btn = tk.Button(self.scrollable_frame, text=data[i]["name"], width=35, anchor="w",
                            bg="#2d2d30", fg="white", relief="flat",
                            command=lambda idx=i: self.show_video(idx))
            btn.pack(padx=5, pady=2)
            self.video_buttons.append(btn)
        self.loaded_count = next_count

    def on_scroll(self, event):
        # scroll xuống gần cuối thì load thêm video
        if self.canvas.yview()[1] > 0.9:
            if self.loaded_count < len(data):
                self.load_more_videos()

    def show_video(self, index):
        video = data[index]
        self.title_label.config(text=f"🎬 {video['name']}", fg="#00ff99")

        info_text = f"• Views: {video['views']}\n" \
                    f"• Likes: {video['like']}\n" \
                    f"• Dislikes: {video['dislike']}\n" \
                    f"• Length: {video['length']}s\n" \
                    f"• Genre: {video.get('genre','N/A')}"
        self.info_label.config(text=info_text)

        # Xóa gợi ý cũ
        for widget in self.suggest_frame.winfo_children():
            widget.destroy()

        recs = recommend(index)
        for i, rec_name in enumerate(recs):
            rec_index = next((idx for idx, v in enumerate(data) if v['name']==rec_name), None)
            if rec_index is not None:
                btn = tk.Button(self.suggest_frame, text=rec_name, width=25, height=2, wraplength=180,
                                bg="#333", fg="white", relief="raised",
                                command=lambda idx=rec_index: self.show_video(idx))
                btn.grid(row=i//4, column=i%4, padx=5, pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeStyleApp(root)
    root.mainloop()
