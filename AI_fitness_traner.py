import threading
from openai import OpenAI
from customtkinter import*
import thread
import speech_recognition as sr
import pyaudio
import database
import torch
import sounddevice as sd
from tkcalendar import Calendar
from tkinter import filedialog
import base64
import mimetypes
from PIL import Image

def AI_fitness_traner_opening(is_aftarisation, aftarisation_login):
    device = torch.device("cpu")
    text_to_voice_model, example_text = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",language="ru", speaker="v3_1_ru")
    client = OpenAI(base_url = "http://localhost:11434/v1", api_key = "ollama")
    chat_history = [{"role":"system", "content":"Ты — фитнес тренер, твоя задача помогать пользователю на любую тему, связанную со спортом.Ты ОБЯЗАН ОТВЕЧАТЬ ТОЛЬКО НА РУССКОМ ЯЗЫКЕ"}]

    recognition = sr.Recognizer()
    recognition.pause_threshold = 2

    main_root = CTkToplevel()
    main_root.geometry("900x700")
    main_root.title("ИИ Фитнес Тренер")
    set_appearance_mode("Dark")

    def sanding_message():
        sanded_message = text_input_box.get("1.0", "end")
        chat_history.append({"role":"user", "content": sanded_message})

        if len(sanded_message) <= 25:
            user_message_height_count = 0.8

        else:
            user_message_height_count = 0.75

        user_message_text_box = CTkTextbox(chat_frame, wrap = "word", font = ("Arial", 12), height = len(sanded_message)* user_message_height_count)
        user_message_text_box.pack(pady=10, side = "top", anchor = "e")
        user_message_text_box.insert("1.0", sanded_message)

        text_input_box.delete("1.0", "end")

        response = client.chat.completions.create(model = "qwen2.5:7b", messages=chat_history, temperature = 0.7, max_tokens = 1000)

        bot_response = response.choices[0].message.content

        chat_history.append({"role": "assistant", "content": bot_response})

        bot_message_text_box = CTkTextbox(chat_frame, wrap = "word", font = ("Arial", 12), height = len(bot_response)*0.75)
        bot_message_text_box.pack(side = "top", anchor = "w", pady = 10)
        bot_message_text_box.insert("1.0", bot_response)

    def sanding_message_thread():
        thread = threading.Thread(target = sanding_message)
        thread.daemon = True
        thread.start()

    def voice_info_input():
        with sr.Microphone() as sound:
            recognition.adjust_for_ambient_noise(sound, duration = 0.5)
            try:
                audio = recognition.listen(sound, timeout = 3)
                text = recognition.recognize_google(audio, language = "ru-RU").lower()

            except sr.WaitTimeoutError:
                text = ""
                text = "Ошибка"
            except sr.UnknownValueError:
                text = ""
                text = "Ошибка"
            except sr.RequestError:
                text = ""
                text = "Ошибка"

        text_input_box.insert("end", f" {text}")
        speak_button.configure(fg_color="#1f6aa5")

    def voice_info_input_thread():
        thread2 = threading.Thread(target = voice_info_input)
        thread2.daemon = True
        thread2.start()
        speak_button.configure(fg_color = "green")

    def image_analising():
        opened_file = filedialog.askopenfilename(title="Выберите фото с блюдом",filetypes=[("Изображения", "*.jpg *.jpeg *.png")])
        if opened_file:
            with open(opened_file, "rb") as file:
                base64_image = base64.b64encode(file.read()).decode("utf-8")
            mime_type, _ = mimetypes.guess_type(opened_file)

            image_frame = CTkFrame(chat_frame, width = 170, height = 170, corner_radius=10, fg_color = "#1d1e1e")
            image_frame.pack(side = "top", anchor = "e", pady = 10)

            pil_image = Image.open(opened_file)
            message_image = CTkImage(light_image = pil_image, dark_image = pil_image, size = (150, 150))

            image_label = CTkLabel(image_frame, image = message_image, text = "")
            image_label.place(relx = .5, rely = .5, anchor = CENTER)

            response_load_label = CTkLabel(chat_frame, text = "Думаю...", fg_color = "#1d1e1e", width = 70, corner_radius = 10)
            response_load_label.pack(side="top", anchor="w", pady=10)

            image_response = client.chat.completions.create(model = "qwen3-vl:8b", max_tokens = 10000, messages = [{"role":"user", "content": [{"type":"text", "text":"Распознай блюдо на фото и напиши кбжу, ответь кратко"}, {"type":"image_url","image_url":{"url":f"data:{mime_type};base64,{base64_image}"}}]}])
            response_text = image_response.choices[0].message.content

            chat_history.append({"role":"assistant", "content":f"Анализ изображения: {response_text}"})

            response_load_label.destroy()
            image_bot_message_text_box = CTkTextbox(chat_frame, wrap="word", font=("Arial", 12),height=len(response_text) * 0.75)
            image_bot_message_text_box.pack(side="top", anchor="w", pady=10)
            image_bot_message_text_box.insert("1.0", response_text)

    def image_analising_thread():
        image_analising_thread = threading.Thread(target = image_analising)
        image_analising_thread.daemon = True
        image_analising_thread.start()

    text_frame = CTkFrame(main_root, width = 470, height = 100, fg_color = "#1d1e1e")
    text_frame.place(relx = .3, rely = .9, anchor = CENTER)

    text_input_box = CTkTextbox(main_root, wrap = "word", height = 75, width = 360, fg_color = "#1d1e1e", bg_color = "#1d1e1e")
    text_input_box.place(relx = .25, rely = .89, anchor = CENTER)

    send_button = CTkButton(main_root, text = "⯈",width = 10, corner_radius = 10, bg_color = "#1d1e1e", command = sanding_message_thread)
    send_button.place(relx = .475, rely = .87, anchor = CENTER)

    speak_button = CTkButton(main_root, text = "🎤",width = 10, corner_radius = 10, bg_color = "#1d1e1e", command = voice_info_input_thread)
    speak_button.place(relx = .525, rely = .87, anchor = CENTER)

    dialog_button = CTkButton(main_root, text = "📤", width = 80, bg_color = "#1d1e1e", command = image_analising_thread)
    dialog_button.place(relx = .5, rely = .93, anchor = CENTER)

    chat_frame = CTkScrollableFrame(main_root, width = 440, height = 530, corner_radius = 10)
    chat_frame.place(relx = .3, rely  = .41, anchor = CENTER)

    calender = Calendar(main_root, selectmode="day", date_pattern="yyyy-mm-dd", font = "Arial, 15")
    calender.place(relx = .78, rely = .2, anchor = CENTER)

    def create_texting():
        add_texting_date = calender.get_date()

        add_texting_root = CTkToplevel()
        add_texting_root.geometry("400x400")
        add_texting_root.title("Создание заметки")

        add_texting_entry = CTkEntry(add_texting_root, placeholder_text = "Введите название заметки...", width = 350)
        add_texting_entry.place(relx = .5, rely = .08, anchor =  CENTER)

        add_texting_textbox = CTkTextbox(add_texting_root, width = 340, height = 280, corner_radius = 10, fg_color="#343638", border_color = '#565b5e', border_width = 2)
        add_texting_textbox.place(relx = .5, rely = .51, anchor = CENTER)
        add_texting_textbox.delete("1.0", "end")

        def save_add_texting():
            database.insert_texting(aftarisation_login, add_texting_date, f"{add_texting_entry.get()}:{add_texting_textbox.get("1.0", "end-1c")}")
            add_texting_root.destroy()

        save_add_texting_button = CTkButton(add_texting_root, width = 340, text = "Сохранить", command = save_add_texting)
        save_add_texting_button.place(relx = .5, rely = .93, anchor = CENTER)

    def check_texting():
        checking_date = calender.get_date()
        checking_text = database.get_texting(aftarisation_login, checking_date)
        checking_text = checking_text.split(":")
        name = checking_text[0]
        text = checking_text[1]

        check_texting_root = CTkToplevel()
        check_texting_root.geometry("400x400")
        check_texting_root.title("Просмотр заметки")

        check_texting_entry = CTkEntry(check_texting_root, placeholder_text=name, width=350)
        check_texting_entry.place(relx=.5, rely=.08, anchor=CENTER)

        check_texting_textbox = CTkTextbox(check_texting_root, width=340, height=280, corner_radius=10, fg_color="#343638",border_color='#565b5e', border_width=2)
        check_texting_textbox.place(relx=.5, rely=.51, anchor=CENTER)
        check_texting_textbox.delete("1.0", "end")
        check_texting_textbox.insert("1.0",text)

    calender_button = CTkButton(main_root, text = "Создать заметку", width = 170, command = create_texting)
    calender_button.place(relx = .67, rely = .42, anchor = CENTER)

    calender_check_button = CTkButton(main_root, text = "Просмотреть заметку", width = 170, command = check_texting)
    calender_check_button.place(relx = .89, rely = .42, anchor = CENTER)

    #meal_frame = CTkFrame(main_root, width = 350, height = 350, corner_radius = 10)
    #meal_frame.place(relx = .78, rely = .7, anchor = CENTER)

    #meal_label = CTkLabel(main_root, text = "Дневник Питания", font = ("Arial", 30), fg_color="#2b2b2b") #ЦВЕТ ПОД КНОПКИ ДОАВЛЕНИЯ: 3d3d3d И ПОД ГОТОВЫЕ: 1f6aa5
    #meal_label.place(relx = .78, rely = .5, anchor = CENTER)

    #meal_button1 = CTkButton(main_root, text = "Завтрак", font = ("Arial", 20), corner_radius=10, bg_color="#2b2b2b", width = 300, height = 50)
    #meal_button1.place(relx = .78, rely = .6, anchor = CENTER)

    #meal_button2 = CTkButton(main_root, text = "Обед", font = ("Arial", 20), corner_radius=10, bg_color="#2b2b2b", width = 300, height = 50)
    #meal_button2.place(relx = .78, rely = .7, anchor = CENTER)

    #def add_meal():
        #add_meal_root = CTkToplevel()
        #add_meal_root.geometry("400x400")
        #add_meal_root.title("Новый приём пищи")

        #add_meal_entry = CTkEntry(add_meal_root, placeholder_text = "Введите название приёма пищи...", width = 350)
        #add_meal_entry.place(relx = .5, rely = .08, anchor =  CENTER)

        #add_meal_textbox = CTkTextbox(add_meal_root, width = 340, height = 280, corner_radius = 10, fg_color="#343638", border_color = '#565b5e', border_width = 2)
        #add_meal_textbox.place(relx = .5, rely = .51, anchor = CENTER)
        #add_meal_textbox.delete("1.0", "end")
        #add_meal_textbox.insert("1.0", "Введите список продуктов...")

        #def close_add_meal():
            #add_meal_root.destroy()
            #meal_add_button.place(relx=.78, rely=.9, anchor=CENTER)

            #meal_button3 = CTkButton(main_root, text="Перекус", font=("Arial", 20), corner_radius=10, bg_color="#2b2b2b",width=300, height=50)
            #meal_button3.place(relx=.78, rely=.8, anchor=CENTER)

        #save_add_meal_button = CTkButton(add_meal_root, width = 340, text = "Сохранить", command = close_add_meal)
        #save_add_meal_button.place(relx = .5, rely = .93, anchor = CENTER)

    #meal_add_button = CTkButton(main_root, text="+", font=("Arial", 20), corner_radius=10, bg_color="#2b2b2b",width=300, height=50, fg_color="#3d3d3d", command = add_meal)
    #meal_add_button.place(relx=.78, rely=.8, anchor=CENTER)

    def on_closing_add_history():
        if len(chat_history) >= 2 and is_aftarisation == True:
            chat_history.append({"role":"system", "content":"Сейчас ты это программа системного отчёта. Твоя задача проанализировать весь диалог и выдать краткую информацию-вывод из всего диалога.Ты ОБЯЗАН ОТВЕЧАТЬ ТОЛЬКО НА РУССКОМ ЯЗЫКЕ"})
            add_history_response = client.chat.completions.create(model = "qwen2.5:7b", max_tokens = 1000, temperature = 0.7, messages = chat_history)
            add_history_message = add_history_response.choices[0].message.content
            print(add_history_message)
            database.insert_info_to_history(aftarisation_login, add_history_message, "ИИ Фитнес Тренер")
        main_root.destroy()

    main_root.protocol("WM_DELETE_WINDOW", on_closing_add_history)

    main_root.mainloop()

#AI_chat_bot_opening()