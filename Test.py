import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Users\Damian.Zalewski\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

import cv2
import numpy as np


class ImageManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Manager")
        self.root.state('zoomed')  # Zmaksymalizuj okno

        # Aktualny katalog
        self.current_directory = os.getcwd()

        # Konfiguracja układu
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_rowconfigure(9, weight=0)
        self.root.grid_rowconfigure(10, weight=0)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_columnconfigure(2, weight=1)
        self.root.grid_columnconfigure(3, weight=1)

        # Stała szerokość listy plików (0,4% szerokości okna)
        listbox_width = int(self.root.winfo_screenwidth() * 0.025)

        # Ramka na listę plików
        self.file_list_frame = tk.Frame(self.root, borderwidth=2, relief='solid')
        self.file_list_frame.grid(row=0, column=0, rowspan=10, sticky='nsw', padx=5, pady=5)

        # Lista plików
        self.file_list = tk.Listbox(self.file_list_frame, width=listbox_width, selectmode=tk.SINGLE)
        self.file_list.pack(fill=tk.BOTH, expand=True)
        self.file_list.bind('<<ListboxSelect>>', self.show_image)

        # Ramka na obraz
        self.image_frame = tk.Frame(self.root, borderwidth=2, relief='solid')
        self.image_frame.grid(row=0, column=1, columnspan=3, rowspan=2, sticky='nsew', padx=5, pady=5)
        self.image_frame.grid_rowconfigure(0, weight=1)
        self.image_frame.grid_columnconfigure(0, weight=1)

        # Panel obrazu
        #self.image_label = tk.Label(self.image_frame, text="Obraz nie został wybrany")
        #self.image_label.grid(row=0, column=0, sticky='nsew')

        # Ramka na pola tekstowe
        self.text_fields_frame = tk.Frame(self.root)
        self.text_fields_frame.grid(row=3, column=1, columnspan=3, sticky='ew', padx=5, pady=5)
        self.text_fields_frame.grid_columnconfigure(1, weight=1)
        self.text_fields_frame.grid_columnconfigure(2, weight=1)
        self.text_fields_frame.grid_columnconfigure(3, weight=1)

        # Opisy i pola na nową nazwę
        self.label_object_name = tk.Label(self.text_fields_frame, text="Nazwa obiektu:")
        self.label_object_name.grid(row=0, column=1, sticky='w')

        self.object_name_entry = tk.Entry(self.text_fields_frame)
        self.object_name_entry.grid(row=1, column=1, sticky='ew')
        self.object_name_entry.insert(0, "1MSB_A")

        self.label_alarm_name = tk.Label(self.text_fields_frame, text="Nazwa alarmu:")
        self.label_alarm_name.grid(row=0, column=2, sticky='w')

        self.alarm_name_entry = tk.Entry(self.text_fields_frame)
        self.alarm_name_entry.grid(row=1, column=2, sticky='ew')
        self.alarm_name_entry.insert(0, "CommunicationAlarm")

        self.label_image_number = tk.Label(self.text_fields_frame, text="Numer zdjęcia:")
        self.label_image_number.grid(row=0, column=3, sticky='w')

        self.image_number_entry = tk.Entry(self.text_fields_frame)
        self.image_number_entry.grid(row=1, column=3, sticky='ew')
        self.image_number_entry.insert(0, "01")

        self.label_date = tk.Label(self.text_fields_frame, text="Data:")
        self.label_date.grid(row=2, column=1, sticky='w')

        self.date_entry = tk.Entry(self.text_fields_frame)
        self.date_entry.grid(row=3, column=1, sticky='ew')
        self.date_entry.insert(0, "240912")

        self.label_initials = tk.Label(self.text_fields_frame, text="Inicjały:")
        self.label_initials.grid(row=2, column=2, sticky='w')

        self.initials_entry = tk.Entry(self.text_fields_frame)
        self.initials_entry.grid(row=3, column=2, sticky='ew')
        self.initials_entry.insert(0, "LL")

        # Ramka na przyciski
        self.button_frame = tk.Frame(self.root, borderwidth=2, relief='solid')
        self.button_frame.grid(row=9, column=1, columnspan=3, sticky='ew', padx=5, pady=5)

        # Przyciski operacji (dopasowane do długości tekstu)
        self.choose_dir_button = tk.Button(self.button_frame, text="Wybierz katalog", command=self.choose_directory)
        self.delete_file_button = tk.Button(self.button_frame, text="Usuń plik", command=self.delete_file)
        self.rename_file_button = tk.Button(self.button_frame, text="Zmień nazwę", command=self.rename_file)
        self.copy_file_button = tk.Button(self.button_frame, text="Utwórz kopię", command=self.copy_file)
        self.create_originals_button = tk.Button(self.button_frame, text="Originals", command=self.create_originals)
        self.organize_folders_button = tk.Button(self.button_frame, text="Organizuj foldery", command=self.organize_folders)

        self.choose_dir_button.grid(row=0, column=0, sticky='ew', padx=5, pady=5)
        self.delete_file_button.grid(row=0, column=1, sticky='ew', padx=5, pady=5)
        self.rename_file_button.grid(row=0, column=2, sticky='ew', padx=5, pady=5)
        self.copy_file_button.grid(row=1, column=0, columnspan=3, sticky='ew', padx=5, pady=5)
        self.create_originals_button.grid(row=2, column=0, columnspan=3, sticky='ew', padx=5, pady=5)
        self.organize_folders_button.grid(row=3, column=0, columnspan=3, sticky='ew', padx=5, pady=5)

        # Ustawienie kolumn na odpowiednią szerokość
        self.root.columnconfigure(1, weight=1)
        self.root.columnconfigure(2, weight=1)
        self.root.columnconfigure(3, weight=1)

        # Przechowuje aktualny obraz
        self.image = None
        self.display_image = None
        self.image_path = None
        self.image_scale = 1.0
        self.load_image_list()

        # Sprawdzenie, czy folder Originals już istnieje
        self.update_create_originals_button()


        #### changes

        self.start_x = None
        self.start_y = None
        self.rect = None

        self.image_canvas = tk.Canvas(self.image_frame, bg='grey')
        self.image_canvas.grid(row=0, column=0, sticky='nsew')
        self.image_canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.image_canvas.bind("<B1-Motion>", self.on_move_press)
        self.image_canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.image_canvas.bind("<Key>", self.on_key_press)
        self.image_canvas.focus_set()

        self.last_ocr_result = ""

        self.root.bind("<Key>", self.on_key_press)

    def load_image_list(self):
        """Wczytaj listę plików graficznych w bieżącym katalogu."""
        self.file_list.delete(0, tk.END)
        for file in os.listdir(self.current_directory):
            if file.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                self.file_list.insert(tk.END, file)

    def show_image(self, event):
        """Pokaż wybrany obraz obok listy."""
        selected_file = self.file_list.get(self.file_list.curselection())
        self.image_path = os.path.join(self.current_directory, selected_file)
        self.image = Image.open(self.image_path)
        self.display_image = self.image.copy()
        self.image_scale = 2.0
        self.update_image_display()
        self.root.after(100, self.update_image_display)

    def update_image_display(self):
        """Zaktualizuj wyświetlany obraz."""
        if self.display_image:
            frame_width = self.image_frame.winfo_width()
            frame_height = self.image_frame.winfo_height()

            img_width, img_height = self.display_image.size
            scale_factor = min(frame_width / img_width, frame_height / img_height)

            resized_image = self.display_image.resize(
                (int(img_width * scale_factor), int(img_height * scale_factor))
            )

            img = ImageTk.PhotoImage(resized_image)
            self.image_canvas.image = img  # Zachowaj referencję, żeby nie zniknęło
            self.image_canvas.delete("all")  # Usuń poprzedni obraz, jeśli jest
            self.image_canvas.create_image(0, 0, anchor="nw", image=img)

            # Zaktualizuj skalę, żeby później wiedzieć jak przeliczać współrzędne
            self.image_scale = resized_image.width / self.image.width

    def choose_directory(self):
        """Pozwól użytkownikowi wybrać katalog."""
        new_dir = filedialog.askdirectory()
        if new_dir:
            self.current_directory = new_dir
            self.load_image_list()
            self.update_create_originals_button()

    def delete_file(self):
        """Usuń wybrany plik w bieżącym katalogu."""
        if self.image_path:
            os.remove(self.image_path)
            self.image_path = None
            self.image = None
            self.display_image = None
            self.load_image_list()
            self.image_canvas.delete("all")
            self.image_canvas.create_text(10, 10, anchor="nw", text="Obraz nie został wybrany", fill="gray")

    def rename_file(self):
        """Zmień nazwę wybranego pliku w bieżącym katalogu."""
        if self.image_path:
            new_name = self.construct_new_filename()
            new_path = os.path.join(self.current_directory, new_name)
            os.rename(self.image_path, new_path)
            self.image_path = None
            self.image = None
            self.display_image = None
            self.load_image_list()
            self.image_canvas.delete("all")
            self.image_canvas.create_text(10, 10, anchor="nw", text="Obraz nie został wybrany", fill="gray")

    def copy_file(self):
        """Utwórz kopię wybranego pliku w bieżącym katalogu."""
        if self.image_path:
            new_name = self.construct_new_filename()
            copy_path = os.path.join(self.current_directory, new_name)

            # Jeśli plik już istnieje, zwiększ numer
            copy_path = self.check_existing_filename(copy_path)

            with open(self.image_path, 'rb') as src, open(copy_path, 'wb') as dst:
                dst.write(src.read())
            self.load_image_list()

    def check_existing_filename(self, file_path):
        """Sprawdź, czy plik o tej nazwie już istnieje. Jeśli tak, zwiększ numer."""
        base_name, extension = os.path.splitext(file_path)
        counter = 1
        while os.path.exists(file_path):
            new_number = f"{counter:02d}"
            base_name_parts = base_name.split('-')
            base_name_parts[2] = new_number  # Zmień numer zdjęcia (trzecia część)
            base_name = '-'.join(base_name_parts)
            file_path = base_name + extension
            counter += 1
        return file_path

    def construct_new_filename(self):
        """Konstrukcja nowej nazwy pliku z 5 pól."""
        object_name = self.object_name_entry.get()
        alarm_name = self.alarm_name_entry.get()
        image_number = self.image_number_entry.get()
        date = self.date_entry.get()
        initials = self.initials_entry.get()

        new_name = f"{object_name}-{alarm_name}-{image_number}-{date}-{initials}.png"
        return new_name

    def create_originals(self):
        """Utwórz folder 'Originals' i skopiuj tam wszystkie pliki graficzne."""
        originals_dir = os.path.join(self.current_directory, 'Originals')

        if not os.path.exists(originals_dir):
            os.makedirs(originals_dir)
            for file in os.listdir(self.current_directory):
                if file.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')) and file != 'Originals':
                    shutil.copy(os.path.join(self.current_directory, file), originals_dir)
        self.update_create_originals_button()

    def update_create_originals_button(self):
        """Aktualizuj stan przycisku 'Originals' w zależności od istnienia folderu 'Originals'."""
        originals_dir = os.path.join(self.current_directory, 'Originals')
        if os.path.exists(originals_dir):
            self.create_originals_button.config(state=tk.DISABLED)
        else:
            self.create_originals_button.config(state=tk.NORMAL)

    def organize_folders(self):
        """Stwórz foldery według nazw obiektów i przekopiuj pliki do odpowiednich folderów."""
        for file in os.listdir(self.current_directory):
            if file.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                base_name = file.split('-')[0]
                object_folder = os.path.join(self.current_directory, base_name)
                screenshots_folder = os.path.join(object_folder, 'Screenshots with changed labels')

                if not os.path.exists(object_folder):
                    os.makedirs(screenshots_folder)
                elif not os.path.exists(screenshots_folder):
                    os.makedirs(screenshots_folder)

                shutil.copy(os.path.join(self.current_directory, file), screenshots_folder)

    ###3 def added

    def on_button_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        if self.rect:
            self.image_canvas.delete(self.rect)
        self.rect = self.image_canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y,
                                                       outline='red')

    def on_move_press(self, event):
        curX, curY = event.x, event.y
        self.image_canvas.coords(self.rect, self.start_x, self.start_y, curX, curY)

    def on_button_release(self, event):
        # Możesz tu wywołać OCR na zaznaczonym fragmencie
        x1, y1, x2, y2 = self.image_canvas.coords(self.rect)
        self.perform_ocr_on_region(int(x1), int(y1), int(x2), int(y2))

    def on_key_press(self, event):
        # Obsługa klawiszy 1,2,3... do przypisywania OCR wyniku do pól
        if event.char in ['1', '2', '3', '4', '5']:
            self.assign_ocr_result_to_field(int(event.char))

    def perform_ocr_on_region(self, x1, y1, x2, y2):
        if self.display_image:
            left = int(min(x1, x2) / self.image_scale)
            top = int(min(y1, y2) / self.image_scale)
            right = int(max(x1, x2) / self.image_scale)
            bottom = int(max(y1, y2) / self.image_scale)

            cropped = self.image.crop((left, top, right, bottom))

            cropped = cropped.resize((cropped.width * 3, cropped.height * 3), Image.LANCZOS)

            cropped.save("debug_cropped.png")
            print("Zapisano surowy wycinek: debug_cropped.png")

            # Próbuj najpierw bez preprocessingu:
            try:
                custom_config = r'--oem 3 --psm 6'
                text = pytesseract.image_to_string(cropped, lang='eng', config=custom_config)
                print("OCR bez preprocessingu:", text)
            except Exception as e:
                print("Błąd OCR:", e)
                return

            #preprocess:
            processed_cropped = self.preprocess_for_ocr(cropped)
            processed_cropped.save("debug_processed_cropped.png")
            print("Zapisano obraz po preprocessingu: debug_processed_cropped.png")

            try:
                text_processed = pytesseract.image_to_string(processed_cropped, lang='eng', config=custom_config)
                print("OCR z preprocessingiem:", text_processed)
            except Exception as e:
                print("Błąd OCR po preprocessingu:", e)
                return

            self.last_ocr_result = text.strip()
            self.show_ocr_result(text)

    def show_ocr_result(self, text):
        """Wyświetla wynik OCR na obrazie lub w okienku."""
        messagebox.showinfo("Wynik OCR", text.strip())

    def assign_ocr_result_to_field(self, key_number):
        if not self.last_ocr_result:
            messagebox.showwarning("Brak wyniku OCR", "Najpierw zaznacz region i wykonaj OCR.")
            return
        if key_number == 1:
            self.object_name_entry.delete(0, tk.END)
            self.object_name_entry.insert(0, self.last_ocr_result)
        elif key_number == 2:
            self.alarm_name_entry.delete(0, tk.END)
            self.alarm_name_entry.insert(0, self.last_ocr_result)
        elif key_number == 3:
            self.image_number_entry.delete(0, tk.END)
            self.image_number_entry.insert(0, self.last_ocr_result)
        elif key_number == 4:
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, self.last_ocr_result)
        elif key_number == 5:
            self.initials_entry.delete(0, tk.END)
            self.initials_entry.insert(0, self.last_ocr_result)

    def assign_ocr_to_first_empty(self):
        if not self.object_name_entry.get().strip():
            self.object_name_entry.insert(0, self.last_ocr_result)
        elif not self.alarm_name_entry.get().strip():
            self.alarm_name_entry.insert(0, self.last_ocr_result)
        elif not self.image_number_entry.get().strip():
            self.image_number_entry.insert(0, self.last_ocr_result)
        elif not self.date_entry.get().strip():
            self.date_entry.insert(0, self.last_ocr_result)
        elif not self.initials_entry.get().strip():
            self.initials_entry.insert(0, self.last_ocr_result)

    def preprocess_for_ocr(self, pil_img):
        # Zamień PIL na numpy array (RGB)
        img = np.array(pil_img)

        # --- Usuń żółtą ramkę ---
        # Żółty: R i G wysokie, B niskie
        yellow_mask = (img[:, :, 0] > 200) & (img[:, :, 1] > 200) & (img[:, :, 2] < 150)

        # --- Usuń czerwoną ramkę ---
        # Czerwony: R wysoki, G i B niskie
        red_mask = (img[:, :, 0] > 200) & (img[:, :, 1] < 100) & (img[:, :, 2] < 100)

        # Zamień piksele na białe tło
        img[yellow_mask | red_mask] = [255, 255, 255]

        # Konwersja na szarość
        img_gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

        # Progowanie Otsu
        _, img_thresh = cv2.threshold(img_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        return Image.fromarray(img_thresh)




    #     img = np.array(pil_img.convert('L'))  # Konwersja do szarości
    #
    #     # Sprawdzenie średniej jasności
    #     mean_brightness = img.mean()
    #     if mean_brightness < 127:
    #         # Tło ciemne, więc inwersja by tekst był czarny na białym tle
    #         img = 255 - img
    #
    #     # Progowanie adaptacyjne
    #     img_thresh = cv2.adaptiveThreshold(
    #         img, 255,
    #         cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    #         cv2.THRESH_BINARY,
    #         7, -4
    #     )
    #
    #     # Morfologiczne otwarcie, aby usunąć szumy
    #     #kernel = np.ones((5, 5), np.uint8)  # silniejsze czyszczenie szumów
    #     #img_open = cv2.morphologyEx(img_thresh, cv2.MORPH_OPEN, kernel)
    #
    #     img_blur = cv2.GaussianBlur(img_thresh, (5, 5), 1)
    #     processed_img = Image.fromarray(img_blur)
    #     return processed_img

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageManagerApp(root)
    root.mainloop()