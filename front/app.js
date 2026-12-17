let token = null;
let role = null;
const message = document.getElementById("message");

async function api(url, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (token) headers.Authorization = `Bearer ${token}`;
    if (options.body) headers["Content-Type"] = "application/json";
    const response = await fetch(url, { ...options, headers });
    const data = response.status === 204 ? null : await response.json();
    if (!response.ok) throw new Error(data?.error || "Erreur");
    return data;
}

document.getElementById("loginForm").addEventListener("submit", async e => {
    e.preventDefault();
    try {
        const data = await api("/api/auth/login", {
            method: "POST",
            body: JSON.stringify({
                username: document.getElementById("username").value,
                password: document.getElementById("password").value
            })
        });
        token = data.token;
        role = data.user.role;
        message.textContent = `Connecté : ${data.user.username}`;
        document.getElementById("logout").hidden = false;
        document.getElementById("reservationSection").hidden = role !== "club";
        document.getElementById("myReservations").hidden = role !== "club";
        document.getElementById("adminSection").hidden = role !== "admin";
    } catch (error) {
        message.textContent = error.message;
    }
});

document.getElementById("logout").addEventListener("click", () => {
    token = null;
    role = null;
    document.getElementById("logout").hidden = true;
    document.getElementById("reservationSection").hidden = true;
    document.getElementById("myReservations").hidden = true;
    document.getElementById("adminSection").hidden = true;
    message.textContent = "Déconnexion effectuée";
});

document.getElementById("loadEquipment").addEventListener("click", async () => {
    try {
        const data = await api("/api/equipements");
        const list = document.getElementById("equipmentList");
        list.replaceChildren();
        (data.equipements || data).forEach(item => {
            const li = document.createElement("li");
            li.textContent = `${item.id} — ${item.nom}`;
            list.appendChild(li);
        });
    } catch (error) {
        message.textContent = error.message;
    }
});


document.getElementById("reservationForm").addEventListener("submit", async e => {
    e.preventDefault();

    const messageReservation = document.getElementById("message-reservation");

    try {
        const data = await api("/api/reservations", {
            method: "POST",
            body: JSON.stringify({
                equipement_id: Number(document.getElementById("equipmentId").value),
                date_debut: document.getElementById("startDate").value.replace("T", " "),
                date_fin: document.getElementById("endDate").value.replace("T", " ")
            })
        });

        messageReservation.textContent = `Réservation créée : ${data.reservation_id}`;

    } catch (error) {
        messageReservation.textContent = error.message;
    }
});


document.getElementById("loadReservations").addEventListener("click", async () => {
    try {
        const data = await api("/api/reservations/mes");
        const list = document.getElementById("reservationList");
        list.replaceChildren();
        (data.reservations || []).forEach(item => {
            const li = document.createElement("li");
            li.textContent = `Réservation ${item.id} — équipement ${item.equipement_id} — ${item.statut}`;
            list.appendChild(li);
            if (item.statut === "confirmee") {
                const button = document.createElement("button");
                button.textContent = "Annuler";
                button.addEventListener("click", async () => {
                    try {
                        await api(`/api/reservations/${item.id}`, { method: "DELETE" });
                        li.textContent = `Réservation ${item.id} annulée`;
                    } catch (error) {
                        message.textContent = error.message;
                    }
                });
                li.appendChild(button);
            }
        });
    } catch (error) {
        messageReservation.textContent = error.message;
    }
});

document.getElementById("loadAllReservations").addEventListener("click", async () => {
    try {
        const data = await api("/api/reservations");
        const list = document.getElementById("adminReservationList");
        list.replaceChildren();
        (data.reservations || []).forEach(item => {
            const li = document.createElement("li");
            li.textContent = `Réservation ${item.id} — club ${item.club_id} — équipement ${item.equipement_id} — ${item.statut}`;
            list.appendChild(li);
        });
    } catch (error) {
        message.textContent = error.message;
    }
});
