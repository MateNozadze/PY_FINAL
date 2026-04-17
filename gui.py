import tkinter as tk
from tkinter import filedialog, messagebox
from final import CSV_Reader, BabyNameProcess, Visualizer, DB_Saver

# გლობალური ობიექტები მონაცემების შესანახად
processor = None
db_manager = None


class GUI:
    def __init__(self, window):# GUI კლასის კონსტრუქტორი
        self.window = window# მთავარი ფანჯარა
        self.window.title("Baby Names GUI")# ფანჯრის სათაური
        self.window.geometry("400x250")

        # GUI კომპონენტების შექმნა
        self.lbl = tk.Label(window, text="Baby Names Data Processor", width=40)#ლეიბლი
        self.btn_load = tk.Button(window, text="Load CSV", width=25)# CSV ფაილის ჩატვირთვის ღილაკი
        self.btn_visualize = tk.Button(window, text="Visualize Data", width=25)#მონაცემების ვიზუალიზაცის ღილაკი
        self.btn_save_db = tk.Button(window, text="Save to Database", width=25)#მონაცემების ბაზაში შენახვის ღილაკი
        # კომპონენტების განლაგება ფანჯარაში
        self.lbl.pack(pady=10)
        self.btn_load.pack(pady=5)
        self.btn_visualize.pack(pady=5)
        self.btn_save_db.pack(pady=5)
        # ღილაკების ფუნქციების დაკავშირება
        self.btn_load.bind("<Button-1>", self.load_csv)
        self.btn_visualize.bind("<Button-1>", self.visualize)
        self.btn_save_db.bind("<Button-1>", self.save_to_db)


    def load_csv(self, event):
        """CSV ფაილის არჩევა და დამუშავება"""
        global processor
        filepath = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if filepath:#თუ ფაილი არსებობს
            loader = CSV_Reader(filepath)#CSV_Reader ობიექტის შექმნა
            df_raw = loader.load_data()#CSV-დან მონაცემების წაკითხვა
            if df_raw is not None:
                processor = BabyNameProcess(df_raw)
                processor.struct_data()# მონაცემების სტრუქტურირება
                messagebox.showinfo("Success", f"CSV loaded: {len(df_raw)} rows")
            else:
                messagebox.showwarning("Error", "Failed to load CSV")

    def visualize(self, event):
        """მონაცემების ვიზუალიზაცია Matplotlib-ით"""
        if processor:#თუ მონაცემები გვაქვს და დამუშავდა
            Visualizer.plot_all(processor)
        else:
            messagebox.showwarning("Warning", "Load CSV first")

    def save_to_db(self, event): 
        """მონაცემების შენახვა SQLite3 ბაზაში"""
        if processor:
            global db_manager
            db_manager = DB_Saver(processor.df)# DB_Saver ობიექტის შექმნა
            db_manager.save_to_db()# მონაცემების შენახვა ბაზაში
            messagebox.showinfo("Success", "Data saved to database")
        else:
            messagebox.showwarning("Warning", "Load CSV first")



if __name__ == "__main__":
    window = tk.Tk()#მთავარი ფანჯრის შექმნა
    app = GUI(window)#GUI კლასის ინიციალიზაცია
    window.mainloop()#პროგრმაის ამუშავება
