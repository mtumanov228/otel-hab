import streamlit as st
from datetime import datetime, timedelta
import json
import os

# ДАННЫЕ НОМЕРОВ
rooms_data = [
    {"id": 1, "number": "101", "type": "Стандарт", "floor": 1, "max_guests": 2, "size": 20, "desc": "Уютный номер", "price": 3500, "rating": 4.5},
    {"id": 2, "number": "102", "type": "Стандарт", "floor": 1, "max_guests": 2, "size": 22, "desc": "Вид во двор", "price": 3700, "rating": 4.2},
    {"id": 3, "number": "201", "type": "Люкс", "floor": 2, "max_guests": 3, "size": 35, "desc": "С гостиной", "price": 6500, "rating": 4.8},
    {"id": 4, "number": "301", "type": "Семейный", "floor": 3, "max_guests": 4, "size": 45, "desc": "Две спальни", "price": 8500, "rating": 4.7},
    {"id": 5, "number": "401", "type": "Бизнес", "floor": 4, "max_guests": 2, "size": 30, "desc": "Рабочая зона", "price": 5500, "rating": 4.5},
    {"id": 6, "number": "501", "type": "Студия", "floor": 5, "max_guests": 2, "size": 28, "desc": "Кухонная зона", "price": 5000, "rating": 4.7},
]

# ЗАГРУЗКА БРОНЕЙ
if os.path.exists("bookings.json"):
    with open("bookings.json", "r", encoding="utf-8") as f:
        bookings = json.load(f)
else:
    bookings = []

def save_bookings():
    with open("bookings.json", "w", encoding="utf-8") as f:
        json.dump(bookings, f, ensure_ascii=False, indent=2)

# НАСТРОЙКА САЙТА
st.set_page_config(page_title="Отель Хабаровск", page_icon="🏨", layout="wide")

# ШАПКА
st.markdown("""
<div style="background: #1a1a2e; padding: 30px; border-radius: 15px; text-align: center;">
    <h1 style="color: #c4a747;">🏨 ОТЕЛЬ ХАБАРОВСК</h1>
    <p style="color: white;">Комфортное проживание в центре города</p>
</div>
""", unsafe_allow_html=True)

# САЙДБАР
with st.sidebar:
    st.header("🔍 ФИЛЬТРЫ")
    room_type = st.selectbox("Тип номера", ["Все", "Стандарт", "Люкс", "Семейный", "Бизнес", "Студия"])
    price_range = st.selectbox("Цена", ["Все", "до 5000₽", "5000-10000₽", "от 10000₽"])

# ОТОБРАЖЕНИЕ НОМЕРОВ
st.header("📋 НАШИ НОМЕРА")

filtered_rooms = rooms_data.copy()
if room_type != "Все":
    filtered_rooms = [r for r in filtered_rooms if r["type"] == room_type]
if price_range == "до 5000₽":
    filtered_rooms = [r for r in filtered_rooms if r["price"] <= 5000]
elif price_range == "5000-10000₽":
    filtered_rooms = [r for r in filtered_rooms if 5000 <= r["price"] <= 10000]
elif price_range == "от 10000₽":
    filtered_rooms = [r for r in filtered_rooms if r["price"] >= 10000]

for room in filtered_rooms:
    with st.container():
        st.markdown(f"""
        <div style="background: #16213e; border-radius: 15px; padding: 15px; margin: 10px 0; border-left: 4px solid #c4a747;">
            <h3 style="color: #c4a747;">Номер {room['number']} — {room['type']}</h3>
            <p>💰 {room['price']:,} ₽ / сутки</p>
            <p>📍 Этаж {room['floor']} | 👥 {room['max_guests']} гостей | 📐 {room['size']} м²</p>
            <p>📝 {room['desc']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(f"Выбрать номер {room['number']}", key=f"btn_{room['id']}"):
            st.session_state['selected_room'] = room
            st.success(f"✅ Номер {room['number']} выбран!")

# БРОНИРОВАНИЕ
st.markdown("---")
st.header("📅 БРОНИРОВАНИЕ")

if 'selected_room' in st.session_state:
    room = st.session_state['selected_room']
    st.info(f"**Выбранный номер:** {room['number']} — {room['price']:,} ₽/сутки".replace(",", " "))
    
    col1, col2 = st.columns(2)
    with col1:
        check_in = st.date_input("Дата заезда", datetime.now())
    with col2:
        check_out = st.date_input("Дата выезда", datetime.now() + timedelta(days=1))
    
    nights = (check_out - check_in).days
    if nights > 0:
        total = room['price'] * nights
        st.metric("💎 ИТОГО", f"{total:,} ₽".replace(",", " "), f"{nights} ночей")
        
        name = st.text_input("ФИО")
        phone = st.text_input("Телефон")
        
        if st.button("✅ ЗАБРОНИРОВАТЬ"):
            if name and phone:
                bookings.append({
                    "id": len(bookings)+1,
                    "room_id": room["id"],
                    "room_number": room["number"],
                    "check_in": check_in.strftime("%Y-%m-%d"),
                    "check_out": check_out.strftime("%Y-%m-%d"),
                    "guest_name": name,
                    "guest_phone": phone,
                    "total": total
                })
                save_bookings()
                st.balloons()
                st.success(f"✅ Номер {room['number']} забронирован!")
                del st.session_state['selected_room']
                st.rerun()
            else:
                st.error("Заполните имя и телефон")
else:
    st.warning("Сначала выберите номер в списке выше")

# МОИ БРОНИРОВАНИЯ
st.markdown("---")
st.header("📋 МОИ БРОНИРОВАНИЯ")

if not bookings:
    st.info("У вас пока нет бронирований")
else:
    for b in bookings[-5:]:
        with st.expander(f"{b['room_number']} | {b['check_in']} → {b['check_out']} | {b['guest_name']}"):
            st.write(f"**Сумма:** {b['total']:,} ₽".replace(",", " "))
            st.write(f"**Телефон:** {b['guest_phone']}")