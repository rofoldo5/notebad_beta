const apiUrl = "http://127.0.0.1:8000/notes/"; // Ajustado a tu backend
let editingNoteId = null; // Para rastrear si estamos editando

// Cargar notas al iniciar
loadNotes();

async function saveNote() {
    const title = document.getElementById("noteTitle").value;
    const content = document.getElementById("noteContent").value;
    if (!title || !content) {
        alert("Completa título y contenido antes de guardar.");
        return;
    }

    const url = editingNoteId ? `${apiUrl}${editingNoteId}` : apiUrl;
    const method = editingNoteId ? "PUT" : "POST";

    const response = await fetch(url, {
        method: method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: title, content: content })
    });
    if (response.ok) {
        document.getElementById("noteTitle").value = "";
        document.getElementById("noteContent").value = "";
        cancelEdit(); // Limpiar estado de edición
        loadNotes();
    } else {
        alert("Error al guardar la nota.");
    }
}

async function loadNotes() {
    const response = await fetch(apiUrl);
    const notes = await response.json();
    const notesList = document.getElementById("notesList");
    notesList.innerHTML = "";
    notes.forEach(note => {
        const noteDiv = document.createElement("div");
        noteDiv.className = "note";
        noteDiv.innerHTML = `
            <div>
                <h3>${note.title}</h3>
                <p>${note.content}</p>
                <small>${new Date(note.fecha).toLocaleString()}</small>
            </div>
            <div>
                <button class="edit-btn" onclick="editNote(${note.id}, '${encodeURIComponent(note.content)}')">Editar</button>
                <button onclick="exportNote(${note.id})">Exportar</button>
                <button class="summarize" onclick="summarizeNote()">Resumir</button>
                <button onclick="deleteNote(${note.id})">Eliminar</button>
            </div>
        `;
        notesList.appendChild(noteDiv);
    });
}

async function editNote(id, content) {
    editingNoteId = id;
    
    document.getElementById("noteContent").value = decodeURIComponent(content);
    document.getElementById("cancel-btn").classList.remove("hidden");
}

async function cancelEdit() {
    editingNoteId = null;
    document.getElementById("noteContent").value = "";
    document.getElementById("cancel-btn").classList.add("hidden");
}

async function deleteNote(id) {
    await fetch(`${apiUrl}${id}`, { method: "DELETE" });
    loadNotes();
}

async function exportNote(id) {
    window.location.href = `${apiUrl}export/${id}`; // Usa el endpoint directamente
}

async function summarizeNote() {
    const content = document.getElementById("noteContent").value || "Sugerir una nota simple";
    const response = await fetch(`${apiUrl.replace("/notes/", "/ai/sugerir/")}`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: `prompt=${encodeURIComponent("Genera una sugerencia corta para una nota basada en: " + content)}`
    });
    if (response.ok) {
        const data = await response.json();
        document.getElementById("sugerencia").innerHTML = `<p><strong>Sugerencia IA:</strong> ${data.sugerencia}</p>`;
        document.getElementById("sugerencia").classList.remove("hidden");
        document.getElementById("noteContent").value = data.sugerencia; // Opcional
    } else {
        alert("Error al resumir la nota.");
    }
}