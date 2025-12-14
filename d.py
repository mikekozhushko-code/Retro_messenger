from docx import Document
from docx.shared import Pt, Cm, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement, ns

# --- ФУНКЦІЇ НАЛАШТУВАННЯ СТОРІНКИ ---
def set_margins(section):
    # Поля: 20/20/30/10 мм
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.left_margin = Mm(30)
    section.right_margin = Mm(10)

def create_header_numbering(section):
    # Нумерація сторінок
    header = section.header
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run()
    
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(ns.qn('w:fldCharType'), 'begin')
    run._r.append(fldChar1)
    instrText = OxmlElement('w:instrText')
    instrText.set(ns.qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    run._r.append(instrText)
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(ns.qn('w:fldCharType'), 'end')
    run._r.append(fldChar2)
    
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)

def create_final_parts():
    doc = Document()
    
    # --- СТИЛІ ---
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    paragraph_format = style.paragraph_format
    paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    paragraph_format.space_after = Pt(0)
    paragraph_format.first_line_indent = Cm(1.25)
    paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    section = doc.sections[0]
    set_margins(section)
    create_header_numbering(section)

    # --- ДОПОМІЖНІ ФУНКЦІЇ ---
    def add_section_header(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        run = p.add_run(text.upper())
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        doc.add_paragraph() 

    def add_text(text):
        p = doc.add_paragraph(text)

    def add_list_item(text):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25)
        run = p.add_run("• " + text)

    def add_source_item(index, text):
        # Нумерований список джерел [1] ...
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0) # Джерела зазвичай без відступу першого рядка або з виступом
        p.paragraph_format.left_indent = Cm(1.25) # Відступ всього блоку (опціонально)
        p.paragraph_format.first_line_indent = Cm(-0.63) # Виступ першого рядка
        run = p.add_run(f"{index}. {text}")

    # ==========================================
    # ВИСНОВКИ
    # ==========================================
    
    add_section_header("ВИСНОВКИ")
    
    add_text("У ході виконання курсової роботи було проведено повний цикл розробки веб-орієнтованої інформаційної системи обміну повідомленнями «RetroMessenger», починаючи від аналізу предметної області та вибору технологій і завершуючи тестуванням та налагодженням мережевого розгортання.")
    add_text("На першому етапі роботи було виконано аналіз сучасних засобів комунікації, що дозволило визначити актуальність створення локального веб-месенджера. Було встановлено, що більшість популярних рішень орієнтовані на роботу через глобальну мережу Інтернет та не забезпечують автономності й контролю над даними, що є критично важливим для локальних мереж навчальних та офісних установ.")
    add_text("У процесі проєктування було обґрунтовано вибір мови програмування Python та фреймворку Flask, які забезпечили високу швидкість розробки, гнучкість архітектурних рішень та простоту розгортання. Спроєктовано реляційну базу даних, що відповідає вимогам третьої нормальної форми, а також реалізовано механізми захисту даних відповідно до сучасних вимог інформаційної безпеки.")
    add_text("Практична частина роботи включала реалізацію серверної логіки, клієнтського інтерфейсу та елементів гейміфікації у вигляді віртуального улюбленця Tamagotchi. Особливу увагу було приділено модульності коду, використанню архітектурних патернів та забезпеченню стабільної роботи системи у багатокористувацькому режимі.")
    add_text("Проведене тестування підтвердило коректність роботи основних функціональних модулів та відповідність системи технічному завданню. У ході налагодження було вирішено практичні проблеми мережевого розгортання, пов’язані з налаштуванням брандмауера та параметрів прив’язки сервера.")
    add_text("Таким чином, поставлена мета курсової роботи була досягнута, а всі поставлені завдання — виконані у повному обсязі. Розроблений веб-застосунок може бути використаний як готове рішення для локальних мереж, а також як навчальний приклад побудови клієнт-серверних систем.")
    add_text("Перспективами подальшого розвитку проєкту є:")

    perspectives = [
        "впровадження технології WebSocket для обміну повідомленнями в реальному часі;",
        "розширення ігрової механіки;",
        "реалізація мобільного клієнта;",
        "підвищення рівня безпеки шляхом використання HTTPS та JWT-авторизації."
    ]
    for item in perspectives:
        add_list_item(item)

    doc.add_page_break()

    # ==========================================
    # СПИСОК ДЖЕРЕЛ
    # ==========================================
    
    add_section_header("СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ")
    
    sources = [
        "Документація Python 3.12 [Електронний ресурс]. – Режим доступу: https://docs.python.org/3/",
        "Flask Documentation. Version 3.0.x [Електронний ресурс]. – Режим доступу: https://flask.palletsprojects.com/",
        "Grinberg M. Flask Web Development. — O’Reilly Media, 2018. — 300 p.",
        "SQLAlchemy 2.0 Documentation [Електронний ресурс]. – Режим доступу: https://www.sqlalchemy.org/",
        "Tanenbaum A. S. Computer Networks. — Pearson Education, 2010. — 960 p.",
        "Sommerville I. Software Engineering. — Pearson, 2016. — 800 p.",
        "Nielsen J. Usability Engineering. — Morgan Kaufmann, 1994. — 362 p."
    ]
    
    for i, source in enumerate(sources, 1):
        add_source_item(i, source)

    doc.add_page_break()

    # ==========================================
    # ДОДАТКИ
    # ==========================================
    
    add_section_header("ДОДАТКИ")
    
    # Додаток А
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("Додаток А")
    run.bold = True
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.first_line_indent = Cm(0)
    run_title = p_title.add_run("Лістинг програмного коду")
    run_title.bold = True
    
    add_text("У даному додатку наведено фрагменти програмного коду серверної та клієнтської частин веб-застосунку «RetroMessenger». Лістинг подано з метою демонстрації реалізації основних функціональних можливостей системи та підтвердження практичної частини курсової роботи.")
    
    # Плейсхолдер для коду
    doc.add_paragraph()
    p_code = doc.add_paragraph()
    p_code.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_code = p_code.add_run("👉 [ВСТАВ СЮДИ ВЕСЬ СВІЙ КОД, ЩОБ ЗБІЛЬШИТИ ОБСЯГ]")
    run_code.bold = True
    run_code.font.color.rgb = None # Чорний

    # Збереження
    filename = "Vysnovky_ta_Dodatky.docx"
    doc.save(filename)
    print(f"✅ Файл '{filename}' успішно створено!")

if __name__ == "__main__":
    create_final_parts()