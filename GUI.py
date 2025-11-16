import tkinter as tk
from tkinter import ttk, messagebox
from Train import recommend, data, reset_user, recommend_for_user

VIDEOS_PER_LOAD = 30

class YouTubeStyleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 YouTube Video Recommender")
        self.root.geometry("1000x600")
        self.root.config(bg="#1e1e1e")

        self.left_frame = tk.Frame(root, bg="#252526", width=300)
        self.left_frame.pack(side="left", fill="y")

        search_frame = tk.Frame(self.left_frame, bg="#252526")
        search_frame.pack(fill="x", pady=5, padx=5)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=25, fg="black")
        search_entry.pack(side="left", padx=(0, 5))
        search_btn = tk.Button(search_frame, text="🔍", command=self.filter_videos, bg="#3c3c3c", fg="white")
        search_btn.pack(side="left")
        reset_btn = tk.Button(self.left_frame, text="Reset User Data", bg="#444", fg="white",
                              command=self.reset_user_data)
        reset_btn.pack(fill="x", padx=5, pady=(0, 5))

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
        self.filtered_data = data.copy()
        self.load_video_buttons()

        self.right_frame = tk.Frame(root, bg="#1e1e1e")
        self.right_frame.pack(side="right", fill="both", expand=True)

        self.title_label = tk.Label(self.right_frame, text="🎯 Gợi ý theo hồ sơ người dùng", fg="#00ffff",
                                    bg="#1e1e1e", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=10)

        self.info_label = tk.Label(self.right_frame, text="", fg="#cccccc", bg="#1e1e1e",
                                   font=("Arial", 12), justify="left")
        self.info_label.pack(pady=5, padx=10, anchor="w")

        self.suggest_frame = tk.Frame(self.right_frame, bg="#1e1e1e")
        self.suggest_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.show_recommendations_for_user()

    def load_video_buttons(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.video_buttons = []

        for video in self.filtered_data:
            btn = tk.Button(
                self.scrollable_frame,
                text=f"{video['name']} | {video.get('genre', 'N/A')}",
                width=35, anchor="w",
                bg="#2d2d30", fg="white", relief="flat",
                command=lambda v=video: self.show_video(v)
            )
            btn.pack(padx=5, pady=2)
            self.video_buttons.append(btn)

    def filter_videos(self):
        query = self.search_var.get().strip().lower()
        if query == "":
            self.filtered_data = data.copy()
        else:
            self.filtered_data = [v for v in data if query in v["name"].lower()]
        self.load_video_buttons()

    def reset_user_data(self):
        reset_user()
        messagebox.showinfo("Reset thành công", "Dữ liệu người dùng đã được reset!")
        for widget in self.suggest_frame.winfo_children():
            widget.destroy()
        self.title_label.config(text="🎯 Gợi ý theo hồ sơ người dùng (mới)", fg="#00ffff")
        self.show_recommendations_for_user()

    def show_video(self, video):
        self.title_label.config(text=f"🎬 {video['name']}", fg="#00ff99")
        info_text = f"• Views: {video['views']}\n" \
                    f"• Likes: {video['like']}\n" \
                    f"• Dislikes: {video['dislike']}\n" \
                    f"• Length: {video['length']}s\n" \
                    f"• Genre: {video.get('genre','N/A')}"
        self.info_label.config(text=info_text)

        for widget in self.suggest_frame.winfo_children():
            widget.destroy()

        recs = recommend(video["video_id"])
        for rec_name in recs:
            rec_video = next((v for v in data if v['video_id']==rec_name), None)
            if rec_video is not None:
                btn = tk.Button(
                    self.suggest_frame,
                    text=f"{rec_video['name']} | {rec_video.get('genre','N/A')}",
                    width=25, height=2, wraplength=180,
                    bg="#333", fg="white", relief="raised",
                    command=lambda v=rec_video: self.show_video(v)
                )
                btn.grid(row=recs.index(rec_name)//4, column=recs.index(rec_name)%4, padx=5, pady=5)

    def show_recommendations_for_user(self):
        from Train import recommend_for_user
        for widget in self.suggest_frame.winfo_children():
            widget.destroy()

        recs = recommend_for_user()
        for i, rec_name in enumerate(recs):
            rec_video = next((v for v in data if v['video_id']==rec_name), None)
            if rec_video is not None:
                btn = tk.Button(
                    self.suggest_frame,
                    text=f"{rec_video['name']} | {rec_video.get('genre','N/A')}",
                    width=25, height=2, wraplength=180,
                    bg="#333", fg="white", relief="raised",
                    command=lambda v=rec_video: self.show_video(v)
                )
                btn.grid(row=i//4, column=i%4, padx=5, pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeStyleApp(root)
    root.mainloop()