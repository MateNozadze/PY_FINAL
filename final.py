import pandas as pd
import sqlite3
import threading
import matplotlib.pyplot as plt

class DataHandler:
    """
    მშობელი კლასი რომელიც აერთიანებს მონაცემთა დამუშავების საერთო ლოგიკას.
    შვილობილი კლასები მემკვიდრეობით იღებენ "დატა ფრეიმ" df ატრიბუტს და საერთო get_summary
    """
    def __init__(self, df=None):
        self.df = df
 
    def get_summary(self):#მეთოდი რომელიც ამოწმებს მონაცემების არსებობას
        if self.df is not None:
            return f"data contains {len(self.df)} record" #აბრუნებს ჩანაწერების რაოდენობას
        else:
            return "data is empty"

class CSV_Reader(DataHandler):
    """
    CSV ფაილის წაკითხვის და მონაცემების ჩატვირთვის კლასი.
    უზრუნველყოფს მონაცემთა სტრუქტურირებას და გამართვას.
    """
    def __init__(self, filepath):
        super().__init__() # იძახებს მშობლის კონსტრუქტორს
        self.filepath = filepath#CSV ფაილის გზა

    def load_data(self):#ვკითხულობს CSV ფაილს
        try:
            self.df = pd.read_csv(self.filepath)
            print(f"Loading successful: {self.get_summary()}")
            return self.df
        except FileNotFoundError:#თუ ფაილის წაკითხვა ვერ მოხერხდა
            print("Error: file not found")
        except Exception as e:
            print(f"Unknown error: {e}")

#ამ კლასით ხდება მონაცემების დამუშავება
class BabyNameProcess(DataHandler):
    """
    ბავშვების სახელების მონაცემების დამუშავების კლასი.
    """
    def __init__(self, df):
        super().__init__(df) #გადასცემს მონაცემებს მშობელ კლასს

    def struct_data(self):#ალაგებს მონაცემებს
        if self.df is not None:#მოწმდება მონაემების არსებობა
            #წაისლება არასრული ჩანაწერები
            self.df.dropna(subset=["Child's First Name", "Gender", "Count", "Year of Birth"], inplace=True)
            #სახელების ფორმატს ასწორებს თუ არასწორია ყველას სახელი და გავარი უნდა იწყებოდეს დიდი ასოთი
            self.df["Child's First Name"] = self.df["Child's First Name"].str.capitalize()
            return self.df

    def year_stat(self):#წლებით  დაჯგუფება და რაოდენობის დათვლა
        return self.df.groupby("Year of Birth")["Count"].sum()

    def gender_stat(self):#სქესით  დაჯგუფება და რაოდენობის დათვლა
        return self.df.groupby("Gender")["Count"].sum()

    def top_names(self, n=10):#პოპულარული სახელები დაჯგუფება და რაოდენობის დათვლა
        return self.df.groupby("Child's First Name")["Count"].sum().sort_values(ascending=False).head(n)

    def ethnic_stat(self):#ეთნიკური ჯგუფებით დაჯგუფება და რაოდენობის დათვლა
        return self.df.groupby("Ethnicity")["Count"].sum()
    

#ვინდახავთ მონაცემების შენახვას ბაზაში
class DB_Saver(DataHandler):
    """
    SQLite3 ბაზაში მონაცემების შენახვის კლასი.
    """
    def __init__(self, df, db_name="baby_names.db"):
        super().__init__(df)#გადასცემს მონაცემებს მშობელ კლასს
        self.db_name = db_name#ბაზის სახელი

    def save_to_db(self):
        if self.df is not None:
            with sqlite3.connect(self.db_name) as conn:
                self.df.to_sql("baby_names", conn, if_exists="replace", index=False)
                print("data saved in database")

#ამ კლასით ხდება ფაილში ჩაწერა threadით 
class FileWriterTread(threading.Thread):
    lock = threading.RLock()

    def __init__(self, stats, filename="stats.txt"):
        super().__init__()
        self.stats = stats#მონაცემები სტატისტიკისთვის
        self.filename = filename#ფაილის სახელი რომელშიც ჩაიწერება მონაცემები

    def run(self):# მეთოდი რომელიც ახდენს ფაილში ჩაწერას Treadით
        print(f"{self.name} started writing: ")
        
        FileWriterTread.lock.acquire()# Thread-ების სინქრონიზაციისთვის ერთდროულად ერთი Thread მუშაობს ფაილზე
        try:#ვცადოთ ფაილში ჩაწერა
            with open(self.filename, "w", encoding="utf-8") as file:
                for year, count in self.stats.items():
                    st = f"{year}: {count}\n" #ფაილში იწერება წელი და ბავშვების რაოდენობა 
                    file.write(st)
        except Exception as e: #ვერ მოხერხდა ფაილში ჩაწერა
            print(f"Error in {self.name}: {e}")
        finally:
            FileWriterTread.lock.release()
            
        print(f"{self.name} finished.") # Thread-ის დასრულდა

#კლასი რომელიც გრაფებს აგებს
class Visualizer:
    """
    მონაცემების ვიზუალიზაციის კლასი Matplotlib-ით.
    """
    @staticmethod #
    def plot_all(processor: BabyNameProcess):
        plt.figure(figsize=(14, 10)) #დიაგრამის ზომა
        
        #ხაზოვანი დიაგრამა წლების მიხედვით
        plt.subplot(2,2,1)
        yearly = processor.year_stat()
        plt.plot(yearly.index, yearly.values, marker='s', color='black', linestyle='--')
        plt.title("Yearly Statistics")

        # სვეტოვანი დიაგრამა სქესის მიხედვით
        plt.subplot(2,2,2)
        gender = processor.gender_stat()
        plt.bar(gender.index, gender.values, color=['lightpink', 'skyblue'])
        plt.title("Gender Distribution")

        #წრისული  დიაგრამა ეთნიკური ჯგუფების მიხედვით
        plt.subplot(2,2,3)
        eth = processor.ethnic_stat()
        plt.pie(eth.values, labels=eth.index, autopct='%1.1f%%')# ფერი ავტომატურად ირჩევა
        plt.title("Ethnicity Stats")

        #ჰორიზონტალური სვეტოვანი დიაგრამა პოპულარული სახელების მიხედვით
        plt.subplot(2,2,4)
        top = processor.top_names()
        plt.barh(top.index, top.values, color='lightgreen')
        plt.title("Top 10 Names")

        plt.tight_layout()
        plt.show()




if __name__ == "__main__":
        #წავიკითხოთ მონაცემები CSV-დან
    loader = CSV_Reader("Popular_Baby_Names.csv")
    df_raw = loader.load_data()
    if df_raw is None:  #თუ მონაცემები არაა, გამოვდივართ
        print("No data to process. Exiting.")
        exit()

    #მონაცემების დამუშავება
    processor = BabyNameProcess(df_raw)
    processor.struct_data()#მონაცემების სტრუქტურირება 
    yearly_stats = processor.year_stat()
    

    #ფაილსი ჩაწერა Thread-ით
    writer_thread = FileWriterTread(stats=yearly_stats)
    writer_thread.start() #Thread-ის დაწყება

    #ბაზაში შენახვა
    db_manager = DB_Saver(df=processor.df)
    db_manager.save_to_db()

    #ფაილში არსებული მონაცემების ვიზუალიზაცია
    Visualizer.plot_all(processor)

    #Thread-ის დასრულების მოლოდინი, რათა პროგრამა არ დასრულდეს სანამ ფაილში ჩაწერა არ დასრულდება
    writer_thread.join()