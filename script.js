const API = "http://127.0.0.1:8000/api";

let token = localStorage.getItem("token");

/* ================= LOGIN ================= */
document.getElementById("btnLogin").onclick = function () {
  fetch(API + "/auth/login/", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      username: document.getElementById("luser").value,
      password: document.getElementById("lpass").value
    })
  })
  .then(res => res.json())
  .then(data => {
    if (data.access) {
      token = data.access;
      localStorage.setItem("token", token);
      alert("Login success ✅");
      loadApp();
    } else {
      alert("Login failed ❌");
    }
  });
};

/* ================= REGISTER ================= */
document.getElementById("btnRegister").onclick = function () {
  fetch(API + "/auth/register/", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      username: document.getElementById("ruser").value,
      password: document.getElementById("rpass").value
    })
  })
  .then(res => res.json())
  .then(() => alert("Registered! Now login"));
};

/* ================= LOAD APP ================= */
function loadApp() {
  document.getElementById("bottomNav").style.display = "flex";
  loadProfile();
  loadRoutes();
  loadComplaints();
  loadReminders();
}

/* ================= PROFILE ================= */
function loadProfile() {
  fetch(API + "/profile/", {
    headers: {"Authorization": "Bearer " + token}
  })
  .then(res => res.json())
  .then(data => {
    document.getElementById("gname").innerText = data.username;
    document.getElementById("navUser").innerText = "@" + data.username;
  });
}

/* ================= ROUTES ================= */
function loadRoutes() {
  fetch(API + "/routes/")
  .then(res => res.json())
  .then(data => {
    let html = "";
    data.forEach(r => {
      html += `
        <div class="route-card">
          <div class="route-name">${r.name}</div>
          <div>${r.route_type}</div>
        </div>`;
    });
    document.getElementById("routeList").innerHTML = html;
  });
}

/* ================= COMPLAINT ================= */
document.getElementById("btnComplaint").onclick = function () {
  fetch(API + "/complaints/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token
    },
    body: JSON.stringify({
      subject: document.getElementById("csub").value,
      description: document.getElementById("cdesc").value
    })
  })
  .then(() => {
    alert("Complaint added ✅");
    loadComplaints();
  });
};

function loadComplaints() {
  fetch(API + "/complaints/", {
    headers: {"Authorization": "Bearer " + token}
  })
  .then(res => res.json())
  .then(data => {
    let html = "";
    data.forEach(c => {
      html += `
        <div class="complaint-item">
          <b>${c.subject}</b>
          <p>${c.description}</p>
        </div>`;
    });
    document.getElementById("complaintList").innerHTML = html;
  });
}

/* ================= REMINDER ================= */
document.getElementById("btnReminder").onclick = function () {
  fetch(API + "/reminders/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token
    },
    body: JSON.stringify({
      text: document.getElementById("rtext").value
    })
  })
  .then(() => {
    alert("Reminder added ✅");
    loadReminders();
  });
};

function loadReminders() {
  fetch(API + "/reminders/", {
    headers: {"Authorization": "Bearer " + token}
  })
  .then(res => res.json())
  .then(data => {
    let html = "";
    data.forEach(r => {
      html += `
        <div class="reminder-item">
          ${r.text}
        </div>`;
    });
    document.getElementById("reminderList").innerHTML = html;
  });
}

/* ================= LOGOUT ================= */
document.getElementById("btnLogout").onclick = function () {
  localStorage.removeItem("token");
  location.reload();
};