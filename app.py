import streamlit as st
import json
import os
import re

# настройки страницы
st.set_page_config(page_title="Мои рецепты", layout="wide")

# CSS: фон сайта, шапка, боковая панель, карточки, кнопки
st.markdown("""
<style>
/* ФОН ВСЕГО САЙТА: фото еды с лёгким светлым слоем  */
.stApp {
    background-image:
        linear-gradient(rgba(247, 249, 248, 0.88), rgba(234, 243, 238, 0.88)),
        url("https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1600");
    background-size: cover;
    background-attachment: fixed;
    background-position: center;
}

/*  ШАПКА: фото кухни + зелёный градиент  */
.hero-banner {
    background-image:
        linear-gradient(120deg, rgba(45,106,79,0.85) 0%, rgba(82,183,136,0.75) 100%),
        url("https://images.unsplash.com/photo-1543353071-873f17a7a088?w=1600");
    background-size: cover;
    background-position: center;
    padding: 40px 36px;
    border-radius: 24px;
    color: white;
    box-shadow: 0 10px 30px rgba(45,106,79,0.35);
    margin-bottom: 24px;
}
.hero-banner h1 { color: white; margin: 0; }
.hero-banner p { margin: 6px 0 0; opacity: 0.95; font-size: 1.05em; }

/* БОКОВАЯ ПАНЕЛЬ: фото трав с зелёной плёнкой */
section[data-testid="stSidebar"] {
    background-image:
        linear-gradient(rgba(216,243,220,0.92), rgba(183,228,199,0.92)),
        url("https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=800");
    background-size: cover;
    background-position: center;
}

/*  КАРТОЧКИ  */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border-radius: 22px;
    box-shadow: 0 6px 24px rgba(27, 67, 50, 0.10);
    padding: 14px 16px;
    transition: transform .2s ease, box-shadow .2s ease;
    border: 1px solid rgba(45, 106, 79, 0.08);
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 32px rgba(27, 67, 50, 0.18);
}

/*  КНОПКИ  */
div.stButton > button {
    background: linear-gradient(90deg, #2d6a4f, #52b788);
    color: #ffffff !important;
    border: none; border-radius: 14px;
    padding: 0.55em 1.2em; font-weight: 600;
    transition: all .25s ease;
    box-shadow: 0 4px 12px rgba(45, 106, 79, 0.3);
}
div.stButton > button:hover {
    background: linear-gradient(90deg, #40916c, #74c69d);
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 8px 20px rgba(45, 106, 79, 0.45);
}

/*  БЕЙДЖИ КАТЕГОРИЙ  */
.badge {
    display: inline-block; padding: 4px 14px; border-radius: 999px;
    font-size: 0.78em; font-weight: 700; color: #ffffff;
    letter-spacing: 0.3px; box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}
</style>
""", unsafe_allow_html=True)

# файл данных
DATA_FILE = "recipes.json"

def load_recipes():
    """безопасная загрузка JSON с обработкой ошибок."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            st.warning("Файл данных повреждён (ожидался список). Начинаем с пустой базы.")
            return []
        return data
    except (json.JSONDecodeError, OSError) as e:
        st.warning(f"Не удалось загрузить данные: {e}. Начинаем с пустой базы.")
        return []

def save_recipes(recipes):
    """атомарная запись JSON (через временный файл) для защиты от повреждения."""
    tmp = DATA_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(recipes, f, ensure_ascii=False, indent=4)
        os.replace(tmp, DATA_FILE)
    except OSError as e:
        st.error(f"Ошибка сохранения: {e}")

def next_id(recipes):
    """корректная генерация ID, не переиспользующая удалённые."""
    return max([r.get("id", 0) for r in recipes], default=0) + 1

def is_valid_url(url: str) -> bool:
    """простая валидация URL фото."""
    if not url:
        return False
    return bool(re.match(r"^https?://\S+\.(jpg|jpeg|png|webp|gif)(\?\S*)?$", url, re.IGNORECASE)) \
        or url.startswith("https://images.unsplash.com/")

# инициализация состояния
if "recipes" not in st.session_state:
    st.session_state.recipes = load_recipes()
if "delete_confirm" not in st.session_state:
    st.session_state.delete_confirm = None  # id рецепта, ожидающего подтверждения

# категории и фото по умолчанию
CATEGORY_COLORS = {
    "Салат": "#2d6a4f",
    "Суп": "#e76f51",
    "Горячее": "#bc4749",
    "Десерт": "#c77dff",
    "Напиток": "#457b9d"
}
CATEGORY_IMAGES = {
    "Салат": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800",
    "Суп": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=800",
    "Горячее": "https://images.unsplash.com/photo-1544025162-d76694265947?w=800",
    "Десерт": "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=800",
    "Напиток": "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=800"
}

# шапка
st.markdown("""
<div class="hero-banner">
    <h1>Мои любимые рецепты</h1>
    <p>Храни, находи и готовь с удовольствием </p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# ДОБАВЛЕНИЕ РЕЦЕПТА
# ============================================================
with st.sidebar:
    st.header("Новый рецепт")
    with st.form("add_recipe_form", clear_on_submit=True):
        name = st.text_input("Название блюда*")
        category = st.selectbox("Категория", list(CATEGORY_COLORS.keys()))
        ingredients = st.text_area("Ингредиенты (каждый с новой строки)*")
        steps = st.text_area("Шаги приготовления*")
        time = st.number_input("Время (мин)", min_value=1, value=30)
        portions = st.number_input("Порций", min_value=1, value=2)
        image_url = st.text_input("Ссылка на фото (необязательно)")
        submitted = st.form_submit_button("Сохранить рецепт")

        if submitted:
            if not (name and ingredients and steps):
                st.error("Заполните поля со звёздочкой (*)")
            elif image_url and not is_valid_url(image_url):
                st.error("Ссылка на фото должна быть корректным URL (jpg/png/webp/gif) или ссылкой Unsplash.")
            else:
                new_recipe = {
                    "id": next_id(st.session_state.recipes),
                    "name": name.strip(),
                    "category": category,
                    "ingredients": ingredients,
                    "steps": steps,
                    "time": time,
                    "portions": portions,
                    "image": image_url if image_url else CATEGORY_IMAGES.get(category, "")
                }
                st.session_state.recipes.append(new_recipe)
                save_recipes(st.session_state.recipes)
                st.success(f"Рецепт «{name}» добавлен!")

# ============================================================
# ПРОСМОТР, ПОИСК, ФИЛЬТР
# ============================================================
col1, col2 = st.columns([2, 1])
with col1:
    search_query = st.text_input("Поиск по названию или ингредиенту", "")
with col2:
    categories = ["Все"] + list(CATEGORY_COLORS.keys())
    selected_category = st.selectbox("Фильтр по категории", categories)

filtered = st.session_state.recipes
if search_query:
    q = search_query.lower()
    filtered = [
        r for r in filtered
        if q in r["name"].lower() or q in r["ingredients"].lower()
    ]
if selected_category != "Все":
    filtered = [r for r in filtered if r["category"] == selected_category]

st.markdown(f"### Найдено рецептов: **{len(filtered)}**")

if not filtered:
    st.info("Пока нет рецептов. Добавьте первый через панель слева!")
else:
    cols = st.columns(2)
    for idx, recipe in enumerate(filtered):
        with cols[idx % 2]:
            with st.container(border=True):
                img = recipe.get("image") or CATEGORY_IMAGES.get(recipe["category"], "")
                if img:
                    st.image(img, use_container_width=True)

                st.markdown(f"#### {recipe['name']}")
                color = CATEGORY_COLORS.get(recipe["category"], "#555")
                st.markdown(
                    f'<span class="badge" style="background:{color};">{recipe["category"]}</span>'
                    f' &nbsp;  {recipe["time"]} мин &nbsp;  {recipe.get("portions", 1)} порц.',
                    unsafe_allow_html=True
                )
                st.write("")

                with st.expander("Ингредиенты"):
                    st.write(recipe["ingredients"])
                with st.expander("Приготовление"):
                    st.write(recipe["steps"])

                # ==============================================
                # СЦЕНАРИЙ 3 (КТ-2): РЕДАКТИРОВАНИЕ
                # ==============================================
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("Редактировать", key=f"edit_{recipe['id']}"):
                        st.session_state[f"edit_mode_{recipe['id']}"] = True
                with btn_col2:
                    if st.button("Удалить", key=f"del_{recipe['id']}"):
                        # Не удаляем сразу — запрашиваем подтверждение
                        st.session_state.delete_confirm = recipe["id"]

                # --- Форма редактирования ---
                if st.session_state.get(f"edit_mode_{recipe['id']}"):
                    with st.form(f"edit_form_{recipe['id']}"):
                        st.markdown("**Редактирование рецепта**")
                        new_name = st.text_input("Название", value=recipe["name"], key=f"n_{recipe['id']}")
                        new_cat = st.selectbox(
                            "Категория", list(CATEGORY_COLORS.keys()),
                            index=list(CATEGORY_COLORS.keys()).index(recipe["category"]),
                            key=f"c_{recipe['id']}"
                        )
                        new_ing = st.text_area("Ингредиенты", value=recipe["ingredients"], key=f"i_{recipe['id']}")
                        new_steps = st.text_area("Шаги", value=recipe["steps"], key=f"s_{recipe['id']}")
                        new_time = st.number_input("Время (мин)", min_value=1, value=recipe["time"], key=f"t_{recipe['id']}")
                        new_ports = st.number_input("Порций", min_value=1, value=recipe.get("portions", 2), key=f"p_{recipe['id']}")
                        new_img = st.text_input("Фото (ссылка)", value=recipe.get("image", ""), key=f"img_{recipe['id']}")

                        sub_col1, sub_col2 = st.columns(2)
                        with sub_col1:
                            save_clicked = st.form_submit_button("Сохранить изменения")
                        with sub_col2:
                            cancel_clicked = st.form_submit_button("Отмена")

                        if save_clicked:
                            if not (new_name and new_ing and new_steps):
                                st.error("Заполните обязательные поля.")
                            elif new_img and not is_valid_url(new_img):
                                st.error("Некорректная ссылка на фото.")
                            else:
                                recipe["name"] = new_name.strip()
                                recipe["category"] = new_cat
                                recipe["ingredients"] = new_ing
                                recipe["steps"] = new_steps
                                recipe["time"] = new_time
                                recipe["portions"] = new_ports
                                recipe["image"] = new_img if new_img else CATEGORY_IMAGES.get(new_cat, "")
                                save_recipes(st.session_state.recipes)
                                st.session_state[f"edit_mode_{recipe['id']}"] = False
                                st.success("Изменения сохранены!")
                                st.rerun()

                        if cancel_clicked:
                            st.session_state[f"edit_mode_{recipe['id']}"] = False
                            st.rerun()

# ============================================================
# УДАЛЕНИЕ С ПОДТВЕРЖДЕНИЕМ
# ============================================================
if st.session_state.delete_confirm is not None:
    rid = st.session_state.delete_confirm
    target = next((r for r in st.session_state.recipes if r["id"] == rid), None)
    if target:
        st.warning(f"Удалить рецепт «{target['name']}»? Это действие необратимо.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Да, удалить", key=f"confirm_del_{rid}"):
                st.session_state.recipes = [
                    r for r in st.session_state.recipes if r["id"] != rid
                ]
                save_recipes(st.session_state.recipes)
                st.session_state.delete_confirm = None
                st.rerun()
        with c2:
            if st.button("Отмена", key=f"cancel_del_{rid}"):
                st.session_state.delete_confirm = None
                st.rerun()