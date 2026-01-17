const STORAGE_KEY = 'sf_v4_';
const DB = {
    users: JSON.parse(localStorage.getItem(STORAGE_KEY + 'users')) || [],
    chat: JSON.parse(localStorage.getItem(STORAGE_KEY + 'chat')) || [],
    currentUser: JSON.parse(localStorage.getItem(STORAGE_KEY + 'currentUser')) || null,
    teacherContent: JSON.parse(localStorage.getItem(STORAGE_KEY + 'teacherContent')) || {},
    studentTeachers: JSON.parse(localStorage.getItem(STORAGE_KEY + 'studentTeachers')) || {}
};

const AVATARS = ['https://cdn-icons-png.flaticon.com/512/194/194938.png', 'https://cdn-icons-png.flaticon.com/512/4140/4140048.png', 'https://cdn-icons-png.flaticon.com/512/3135/3135715.png'];
const BOOKS = { elementary: [{ t: 'Азбука', cat: 'Обучение', score: 10, coins: 5 }, { t: 'Сказки', cat: 'Литература', score: 15, coins: 8 }], middle: [{ t: 'Робинзон Крузо', cat: 'Приключения', score: 25, coins: 15 }, { t: 'Физика', cat: 'Наука', score: 30, coins: 18 }], high: [{ t: 'Война и Мир', cat: 'Классика', score: 100, coins: 50 }, { t: 'Python', cat: 'IT', score: 60, coins: 35 }] };
const GAMES = { elementary: [{ t: 'Цвета', icon: '🎨', score: 10, coins: 5 }], middle: [{ t: 'География', icon: '🌍', score: 20, coins: 10 }], high: [{ t: 'Бизнес', icon: '📈', score: 50, coins: 30 }] };

function initDemo() {
    if (DB.users.length === 0) {
        DB.users.push({ id: 'A1B2', name: 'Тест', role: 'student', classStr: '7A', tier: 'middle', score: 500, coins: 150, avatar: AVATARS[1], booksRead: 0, gamesPlayed: 0, readingTimes: {}, gameTimes: {}, teacherCode: null });
    }
    saveDB();
}

function saveDB() {
    localStorage.setItem(STORAGE_KEY + 'users', JSON.stringify(DB.users));
    localStorage.setItem(STORAGE_KEY + 'chat', JSON.stringify(DB.chat));
    localStorage.setItem(STORAGE_KEY + 'currentUser', JSON.stringify(DB.currentUser));
    localStorage.setItem(STORAGE_KEY + 'teacherContent', JSON.stringify(DB.teacherContent));
    localStorage.setItem(STORAGE_KEY + 'studentTeachers', JSON.stringify(DB.studentTeachers));
}

function saveUser() {
    const idx = DB.users.findIndex(u => u.id === DB.currentUser.id);
    if (idx !== -1) DB.users[idx] = DB.currentUser;
    saveDB();
    updateProfileUI();
}

function showToast(msg, type = 'info') {
    const c = document.getElementById('toast-container');
    const t = document.createElement('div');
    t.className = `toast toast-${type}`;
    t.textContent = msg;
    c.appendChild(t);
    setTimeout(() => {
        t.style.opacity = '0';
        setTimeout(() => t.remove(), 300)
    }, 3000);
}

function getTier(c) {
    const n = parseInt(c);
    if (n >= 1 && n <= 4) return 'elementary';
    if (n >= 5 && n <= 9) return 'middle';
    return 'high';
}

function checkRole() {
    document.getElementById('r-master').style.display = document.getElementById('r-role').value === 'teacher' ? 'block' : 'none';
}

function toggleAuth(mode) {
    document.getElementById('login-form').style.display = mode === 'login' ? 'block' : 'none';
    document.getElementById('register-form').style.display = mode === 'register' ? 'block' : 'none';
}

function handleRegister() {
    const name = document.getElementById('r-name').value.trim();
    const role = document.getElementById('r-role').value;
    const cls = document.getElementById('r-class').value.toUpperCase().trim();
    const master = document.getElementById('r-master').value;

    if (!name || !cls) return showToast('Заполните все поля!', 'danger');
    if (role === 'teacher' && master !== 'TEACHER123') return showToast('Неверный код учителя!', 'danger');

    const id = 'ID_' + Math.random().toString(36).substr(2, 6).toUpperCase();
    const tier = getTier(cls);
    const user = {
        id,
        name,
        role,
        classStr: cls,
        tier,
        score: 0,
        coins: 0,
        avatar: AVATARS[Math.floor(Math.random() * AVATARS.length)],
        booksRead: 0,
        gamesPlayed: 0,
        readingTimes: {},
        gameTimes: {},
        teacherCode: null
    };

    DB.users.push(user);
    DB.currentUser = user;
    saveDB();
    showToast(`✅ Аккаунт создан! ID: ${id}`, 'success');
    setTimeout(() => login(user), 500);
}

function handleLogin() {
    const name = document.getElementById('l-name').value.trim();
    const id = document.getElementById('l-id').value.trim();
    if (!name || !id) return showToast('Введите имя и ID!', 'danger');
    const user = DB.users.find(u => u.name === name && u.id === id);
    if (user) login(user);
    else showToast('❌ Аккаунт не найден!', 'danger');
}

function login(user) {
    DB.currentUser = user;
    if (!user.readingTimes) user.readingTimes = {};
    if (!user.gameTimes) user.gameTimes = {};
    saveDB();
    document.getElementById('auth-overlay').style.display = 'none';
    document.getElementById('app').style.display = 'flex';
    updateProfileUI();
    document.getElementById('welcome-msg').innerText = `Добро пожаловать, ${user.name}!`;
    if (user.role === 'teacher') {
        document.getElementById('nav-teacher').style.display = 'block';
        renderTeacherPanel();
    }
    renderDashboard();
    renderLibrary();
    renderGames();
    renderChat();
    renderRating();
    nav('dashboard');
}

function logout() {
    DB.currentUser = null;
    localStorage.removeItem(STORAGE_KEY + 'currentUser');
    location.reload();
}

function updateProfileUI() {
    const u = DB.currentUser;
    document.getElementById('u-name').innerText = u.name;
    document.getElementById('u-class').innerText = u.role === 'teacher' ? 'Учитель' : `${u.classStr}`;
    document.getElementById('current-avatar').src = u.avatar;
    document.getElementById('user-coins').innerText = u.coins;
    document.getElementById('dash-score').innerText = u.score;
    document.getElementById('dash-coins').innerText = u.coins;
    document.getElementById('dash-books').innerText = u.booksRead;
    document.getElementById('dash-games').innerText = u.gamesPlayed;
}

function getStars(score) {
    const stars = Math.floor(score / 50);
    return '⭐'.repeat(Math.max(1, stars)) + ' ' + score;
}

function nav(id) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const t = document.querySelector(`.nav-item[onclick*="${id}"]`);
    if (t) t.classList.add('active');
}

function renderDashboard() {
    updateProfileUI();
    if (DB.currentUser.role === 'student' && !DB.currentUser.teacherCode) {
        document.getElementById('student-join-teacher').style.display = 'block';
    } else {
        document.getElementById('student-join-teacher').style.display = 'none';
    }
}

function renderLibrary() {
    const grid = document.getElementById('library-grid');
    grid.innerHTML = '';
    const tier = DB.currentUser.tier;
    const books = BOOKS[tier] || BOOKS.middle;
    const bookHTML = books.map(b => `<div class="resource-card"><div class="resource-icon">📖</div><div class="resource-title">${b.t}</div><div class="resource-meta">${b.cat}</div><button onclick="startReading('${b.t.replace(/'/g, "\\'")}',${b.score},${b.coins})">Читать (${getStars(b.score)})</button></div>`).join('');

    if (DB.currentUser.role === 'teacher') {
        const teacherContent = DB.teacherContent[DB.currentUser.id] || [];
        const teacherBooks = teacherContent.filter(c => c.type === 'book').map(b => `<div class="resource-card"><div class="resource-icon">📖</div><div class="resource-title">${b.title}</div><div class="resource-meta">От: ${b.teacher}</div><button onclick="startReadingURL('${b.title.replace(/'/g, "\\'")}','${b.url.replace(/'/g, "\\'")}',${b.score},${b.coins})">Открыть (${getStars(b.score)})</button></div>`).join('');
        grid.innerHTML = bookHTML + teacherBooks;
    } else {
        const teacherCode = DB.currentUser.teacherCode;
        if (teacherCode) {
            const teacherContent = DB.teacherContent[teacherCode] || [];
            const teacherBooks = teacherContent.filter(c => c.type === 'book').map(b => `<div class="resource-card"><div class="resource-icon">📖</div><div class="resource-title">${b.title}</div><div class="resource-meta">От: ${b.teacher}</div><button onclick="startReadingURL('${b.title.replace(/'/g, "\\'")}','${b.url.replace(/'/g, "\\'")}',${b.score},${b.coins})">Открыть (${getStars(b.score)})</button></div>`).join('');
            grid.innerHTML = bookHTML + teacherBooks;
        } else {
            grid.innerHTML = bookHTML;
        }
    }
}

function renderGames() {
    const grid = document.getElementById('games-grid');
    grid.innerHTML = '';
    const tier = DB.currentUser.tier;
    const games = GAMES[tier] || GAMES.middle;
    const gameHTML = games.map(g => `<div class="resource-card"><div class="resource-icon">${g.icon}</div><div class="resource-title">${g.t}</div><button onclick="startGame('${g.t.replace(/'/g, "\\'")}',${g.score},${g.coins})">Играть (${getStars(g.score)})</button></div>`).join('');

    if (DB.currentUser.role === 'teacher') {
        const teacherContent = DB.teacherContent[DB.currentUser.id] || [];
        const teacherGames = teacherContent.filter(c => c.type === 'game').map(g => `<div class="resource-card"><div class="resource-icon">🎮</div><div class="resource-title">${g.title}</div><div class="resource-meta">От: ${g.teacher}</div><button onclick="startGameURL('${g.title.replace(/'/g, "\\'")}','${g.url.replace(/'/g, "\\'")}',${g.score},${g.coins})">Открыть (${getStars(g.score)})</button></div>`).join('');
        grid.innerHTML = gameHTML + teacherGames;
    } else {
        const teacherCode = DB.currentUser.teacherCode;
        if (teacherCode) {
            const teacherContent = DB.teacherContent[teacherCode] || [];
            const teacherGames = teacherContent.filter(c => c.type === 'game').map(g => `<div class="resource-card"><div class="resource-icon">🎮</div><div class="resource-title">${g.title}</div><div class="resource-meta">От: ${g.teacher}</div><button onclick="startGameURL('${g.title.replace(/'/g, "\\'")}','${g.url.replace(/'/g, "\\'")}',${g.score},${g.coins})">Открыть (${getStars(g.score)})</button></div>`).join('');
            grid.innerHTML = gameHTML + teacherGames;
        } else {
            grid.innerHTML = gameHTML;
        }
    }
}

function startReading(title, score, coins) {
    const key = `reading_${title}`;
    const startTime = Date.now();
    DB.currentUser.readingTimes[key] = { startTime, score, coins, title, completed: false };
    saveUser();
    showToast(`📖 Начало чтения "${title}". Нужно читать минимум 15 минут...`, 'info');
    const checkInterval = setInterval(() => {
        if (!DB.currentUser.readingTimes[key]) {
            clearInterval(checkInterval);
            return;
        }
        const elapsed = (Date.now() - DB.currentUser.readingTimes[key].startTime) / 60000;
        if (elapsed >= 15 && !DB.currentUser.readingTimes[key].completed) {
            DB.currentUser.readingTimes[key].completed = true;
            DB.currentUser.booksRead++;
            DB.currentUser.score += score;
            DB.currentUser.coins += coins;
            saveUser();
            showToast(`✅ Поздравляем! Вы закончили "${title}"! +${score} баллов, +${coins} монет.`, 'success');
            delete DB.currentUser.readingTimes[key];
            saveUser();
            renderLibrary();
            clearInterval(checkInterval);
        }
    }, 1000);
}

function startReadingURL(title, url, score, coins) {
    const key = `reading_${title}`;
    const startTime = Date.now();
    DB.currentUser.readingTimes[key] = { startTime, score, coins, title, url, completed: false };
    saveUser();
    showToast(`📖 Начало чтения "${title}". Нужно читать минимум 15 минут...`, 'info');
    openContentViewer(title, url);
    const checkInterval = setInterval(() => {
        if (!DB.currentUser.readingTimes[key]) {
            clearInterval(checkInterval);
            return;
        }
        const elapsed = (Date.now() - DB.currentUser.readingTimes[key].startTime) / 60000;
        if (elapsed >= 15 && !DB.currentUser.readingTimes[key].completed) {
            DB.currentUser.readingTimes[key].completed = true;
            DB.currentUser.booksRead++;
            DB.currentUser.score += score;
            DB.currentUser.coins += coins;
            saveUser();
            showToast(`✅ Поздравляем! Вы закончили "${title}"! +${score} баллов, +${coins} монет.`, 'success');
            delete DB.currentUser.readingTimes[key];
            saveUser();
            renderLibrary();
            clearInterval(checkInterval);
        }
    }, 1000);
}

function startGame(title, score, coins) {
    const key = `game_${title}`;
    const startTime = Date.now();
    DB.currentUser.gameTimes[key] = { startTime, score, coins, title, completed: false };
    saveUser();
    showToast(`🎮 Начало игры "${title}". Нужно играть минимум 5 минут...`, 'info');
    const checkInterval = setInterval(() => {
        if (!DB.currentUser.gameTimes[key]) {
            clearInterval(checkInterval);
            return;
        }
        const elapsed = (Date.now() - DB.currentUser.gameTimes[key].startTime) / 60000;
        if (elapsed >= 5 && !DB.currentUser.gameTimes[key].completed) {
            DB.currentUser.gameTimes[key].completed = true;
            DB.currentUser.gamesPlayed++;
            DB.currentUser.score += score;
            DB.currentUser.coins += coins;
            saveUser();
            showToast(`✅ Поздравляем! Вы закончили "${title}"! +${score} баллов, +${coins} монет.`, 'success');
            delete DB.currentUser.gameTimes[key];
            saveUser();
            renderGames();
            clearInterval(checkInterval);
        }
    }, 1000);
}

function startGameURL(title, url, score, coins) {
    const key = `game_${title}`;
    const startTime = Date.now();
    DB.currentUser.gameTimes[key] = { startTime, score, coins, title, url, completed: false };
    saveUser();
    showToast(`🎮 Начало игры "${title}". Нужно играть минимум 5 минут...`, 'info');
    openContentViewer(title, url);
    const checkInterval = setInterval(() => {
        if (!DB.currentUser.gameTimes[key]) {
            clearInterval(checkInterval);
            return;
        }
        const elapsed = (Date.now() - DB.currentUser.gameTimes[key].startTime) / 60000;
        if (elapsed >= 5 && !DB.currentUser.gameTimes[key].completed) {
            DB.currentUser.gameTimes[key].completed = true;
            DB.currentUser.gamesPlayed++;
            DB.currentUser.score += score;
            DB.currentUser.coins += coins;
            saveUser();
            showToast(`✅ Поздравляем! Вы закончили "${title}"! +${score} баллов, +${coins} монет.`, 'success');
            delete DB.currentUser.gameTimes[key];
            saveUser();
            renderGames();
            clearInterval(checkInterval);
        }
    }, 1000);
}

function renderChat() {
    const box = document.getElementById('chat-messages');
    box.innerHTML = '';
    DB.chat.forEach(m => {
        const user = DB.users.find(u => u.name === m.name);
        const avatar = user ? user.avatar : AVATARS[0];
        let content = `<div style="margin:10px 0; padding:10px; background:#f5f5f5; border-radius:6px; display:flex; gap:10px; align-items:flex-start;"><img src="${avatar}" style="width:35px; height:35px; border-radius:50%; flex-shrink:0;"><div style="flex:1;"><b>${m.name}</b>: `;

        if (m.type === 'file') {
            content += `<a href="${m.file}" download style="color:#667eea; text-decoration:underline;">📎 ${m.filename}</a>`;
        } else {
            content += m.text;
        }
        content += '</div></div>';
        box.innerHTML += content;
    });
    box.scrollTop = box.scrollHeight;
}

function sendMsg() {
    const input = document.getElementById('chat-input');
    const txt = input.value.trim();
    if (!txt) return;
    DB.chat.push({ name: DB.currentUser.name, text: txt, type: 'text' });
    saveDB();
    input.value = '';
    renderChat();
}

function uploadFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(event) {
        const fileData = event.target.result;
        DB.chat.push({ name: DB.currentUser.name, type: 'file', filename: file.name, file: fileData });
        saveDB();
        renderChat();
        document.getElementById('chat-file').value = '';
    };
    reader.readAsDataURL(file);
}

function renderRating() {
    const list = document.getElementById('rating-list');
    list.innerHTML = '';
    const sorted = [...DB.users].filter(u => u.role === 'student').sort((a, b) => b.score - a.score);
    sorted.forEach((u, i) => {
        list.innerHTML += `<div style="padding:15px; background:white; margin:10px 0; border-radius:8px; display:flex; gap:15px; align-items:center;"><div style="font-weight:900; color:#667eea; font-size:1.5rem;">#${i+1}</div><img src="${u.avatar}" style="width:50px; height:50px; border-radius:50%;"><div style="flex:1;"><div style="font-weight:700;">${u.name} ${u.id===DB.currentUser.id?'(Вы)':''}</div><div style="color:#999;">${u.classStr}</div></div><div style="font-weight:800; color:#667eea;">${getStars(u.score)}</div></div>`;
    });
}

function showAvatarPicker() {
    document.getElementById('avatar-overlay').style.display = 'block';
    document.getElementById('avatar-picker-modal').style.display = 'block';
    const container = document.getElementById('avatar-options');
    container.innerHTML = AVATARS.map((avatar, i) => `<div style="cursor:pointer; padding:10px; border:2px solid #ddd; border-radius:8px; text-align:center;" onclick="changeAvatar('${avatar}')"><img src="${avatar}" style="width:70px; height:70px; border-radius:50%;"></div>`).join('');
}

function closeAvatarPicker() {
    document.getElementById('avatar-overlay').style.display = 'none';
    document.getElementById('avatar-picker-modal').style.display = 'none';
}

function changeAvatar(avatar) {
    DB.currentUser.avatar = avatar;
    saveUser();
    closeAvatarPicker();
    showToast('✅ Аватар изменён!', 'success');
}

function openContentViewer(title, url) {
    document.getElementById('content-overlay').style.display = 'block';
    document.getElementById('content-viewer-modal').style.display = 'block';
    document.getElementById('content-title').textContent = title;
    document.getElementById('content-iframe').src = url;
}

function closeContentViewer() {
    document.getElementById('content-overlay').style.display = 'none';
    document.getElementById('content-viewer-modal').style.display = 'none';
    document.getElementById('content-iframe').src = '';
}

function renderTeacherPanel() {
    document.getElementById('teacher-code').textContent = DB.currentUser.id;
    renderTeacherContentList();
}

function addTeacherContent() {
    const title = document.getElementById('content-title-input').value.trim();
    const url = document.getElementById('content-url-input').value.trim();
    const type = document.getElementById('content-type-select').value;
    const score = parseInt(document.getElementById('content-score-input').value) || 50;
    const coins = parseInt(document.getElementById('content-coins-input').value) || 25;

    if (!title || !url) return showToast('Заполните все поля!', 'danger');
    if (!url.startsWith('http://') && !url.startsWith('https://')) return showToast('Ссылка должна начинаться с http:// или https://', 'danger');

    if (!DB.teacherContent[DB.currentUser.id]) {
        DB.teacherContent[DB.currentUser.id] = [];
    }

    DB.teacherContent[DB.currentUser.id].push({
        title,
        url,
        type,
        score,
        coins,
        teacher: DB.currentUser.name,
        id: DB.currentUser.id
    });

    saveDB();
    document.getElementById('content-title-input').value = '';
    document.getElementById('content-url-input').value = '';
    document.getElementById('content-score-input').value = '50';
    document.getElementById('content-coins-input').value = '25';
    showToast(`✅ Контент добавлен! ${type === 'book' ? '📖' : '🎮'}`, 'success');
    renderTeacherContentList();
    renderLibrary();
    renderGames();
}

function renderTeacherContentList() {
    const list = document.getElementById('teacher-content-list');
    const content = DB.teacherContent[DB.currentUser.id] || [];
    if (content.length === 0) {
        list.innerHTML = '<p style="color:#999;">Вы ещё не добавили контент</p>';
        return;
    }
    list.innerHTML = content.map((c, i) => `<div style="padding:15px; background:#f9f9f9; margin:10px 0; border-radius:8px; display:flex; justify-content:space-between; align-items:center;"><div><div style="font-weight:700;">${c.type === 'book' ? '📖' : '🎮'} ${c.title}</div><div style="color:#999; font-size:0.9rem;">${getStars(c.score)}</div></div><button onclick="deleteTeacherContent(${i})" style="background:#e74c3c; color:white; border:none; padding:8px 12px; border-radius:6px; cursor:pointer;">✕</button></div>`).join('');
}

function deleteTeacherContent(index) {
    DB.teacherContent[DB.currentUser.id].splice(index, 1);
    saveDB();
    renderTeacherContentList();
    renderLibrary();
    renderGames();
    showToast('✅ Контент удалён', 'success');
}

function joinTeacherClass() {
    const code = prompt('Введите код учителя:');
    if (!code) return;
    connectToTeacherWithCode(code);
}

function showJoinTeacherModal() {
    document.getElementById('join-teacher-overlay').style.display = 'block';
    document.getElementById('join-teacher-modal').style.display = 'block';
    document.getElementById('teacher-code-input').value = '';
    document.getElementById('teacher-code-input').focus();
}

function closeJoinTeacherModal() {
    document.getElementById('join-teacher-overlay').style.display = 'none';
    document.getElementById('join-teacher-modal').style.display = 'none';
}

function connectToTeacher() {
    const code = document.getElementById('teacher-code-input').value.trim();
    if (!code) return showToast('Введите код учителя!', 'danger');
    connectToTeacherWithCode(code);
    closeJoinTeacherModal();
}

function connectToTeacherWithCode(code) {
    const teacher = DB.users.find(u => u.id === code && u.role === 'teacher');
    if (teacher) {
        DB.currentUser.teacherCode = code;
        saveUser();
        showToast(`✅ Вы присоединились к классу ${teacher.name}!`, 'success');
        renderDashboard();
        renderLibrary();
        renderGames();
    } else {
        showToast('❌ Неверный код учителя!', 'danger');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initDemo();
    if (DB.currentUser) {
        document.getElementById('auth-overlay').style.display = 'none';
        document.getElementById('app').style.display = 'flex';
        updateProfileUI();
        document.getElementById('welcome-msg').innerText = `Добро пожаловать, ${DB.currentUser.name}!`;
        if (DB.currentUser.role === 'teacher') {
            document.getElementById('nav-teacher').style.display = 'block';
            renderTeacherPanel();
        }
        renderDashboard();
        renderLibrary();
        renderGames();
        renderChat();
        renderRating();
        nav('dashboard');
    }
});