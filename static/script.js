const district = document.getElementById("district");
const school = document.getElementById("school");
const cls = document.getElementById("class");
const student = document.getElementById("student");

// округ → школы
district.onchange = async () => {
    let res = await fetch(`/schools/${district.value}`);
    let data = await res.json();

    school.innerHTML = '<option>Школа</option>' +
        data.map(s => `<option value="${s[0]}">${s[1]}</option>`).join('');

    document.getElementById("districtValue").innerText =
        district.options[district.selectedIndex].text;
};

// школа → классы
school.onchange = async () => {
    let res = await fetch(`/classes/${school.value}`);
    let data = await res.json();

    cls.innerHTML = '<option>Класс</option>' +
        data.map(c => `<option value="${c[0]}">${c[1]}</option>`).join('');

    document.getElementById("schoolValue").innerText =
        school.options[school.selectedIndex].text;
};

// класс → ученики
cls.onchange = async () => {
    let res = await fetch(`/students/${cls.value}`);
    let data = await res.json();

    student.innerHTML = '<option>Ученик</option>' +
        data.map(s => `<option value="${s[0]}">${s[1]}</option>`).join('');

    document.getElementById("classValue").innerText =
        cls.options[cls.selectedIndex].text;
};

// ученик
student.onchange = () => {
    document.getElementById("studentFullName").innerText =
        student.options[student.selectedIndex].text;
};

// QR
async function generateQR() {
    if (!student.value) {
        alert("Выберите ученика");
        return;
    }

    let formData = new FormData();
    formData.append("student", student.value);

    let res = await fetch('/generate_qr', {
        method: "POST",
        body: formData
    });

    let data = await res.json();

    document.getElementById("qr").src = "/" + data.qr + "?t=" + new Date().getTime();
}