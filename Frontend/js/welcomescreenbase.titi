"use strict";

const $ = id => document.getElementById(id);

const el = {
    forbiddenItemsPopup: $("forbiddenItemsPopup"),
    passportPopup: $("passportPopup"),
    ticketPopup: $("ticketPopup"),
    ticketDate: $("ticketDate"),
    tutorialPopup: $("tutorialPopup"),
    tutorialTitle: $("tutorialTitle"),
    tutorialText: $("tutorialText"),
    tutorialContinue: $("tutorialContinue"),
    passengerName: $("passengerName"),
    nationality: $("nationality"),
    ticketNumber: $("ticketNumber"),
    flightNumber: $("flightNumber"),
    destination: $("destination"),
    passengerCounter: $("passengerCounter"),
    baggageItems: $("baggageItems"),
    cargoItems: $("cargoItems"),
    passportCheck: $("passportCheck"),
    baggageCheck: $("baggageCheck"),
    cargoCheck: $("cargoCheck"),
    ticketCheck: $("ticketCheck"),
    passportMessage: $("passportMessage"),
    ticketMessage: $("ticketMessage"),
    decisionMessage: $("decisionMessage"),
    welcomeScreen: $("welcomeScreen"),
    gameScreen: $("gameScreen"),
    instructionsScreen: $("instructionsScreen"),
    endDayScreen: $("endDayScreen"),
    tutorialScreen: $("tutorialScreen"),
    accountScreen: $("accountScreen"),
    accountUsername: $("accountUsername"),
    accountPassword: $("accountPassword"),
    accountMessage: $("accountMessage")
};

const checks = {
    baggage: el.baggageCheck,
    passport: el.passportCheck,
    ticket: el.ticketCheck,
    cargo: el.cargoCheck
};

const decisions = {
    baggage: null,
    passport: null,
    ticket: null
};

const decisionButtons = {
    baggage: ["baggageAccept", "baggageReject"],
    passport: ["passportAccept", "passportReject"],
    ticket: ["ticketAccept", "ticketReject"]
};

const checklist = [
    [el.baggageCheck, $("baggageMessage"), "Matkatavarat tarkastettu!"],
    [el.cargoCheck, $("cargoMessage"), "Rahtitiedot tarkastettu!"],
    [el.passportCheck, el.passportMessage, "Passi tarkastettu!"],
    [el.ticketCheck, el.ticketMessage, "Lentolippu tarkastettu!"]
];

const passportFields = {
    passportPopupName: "name",
    passportPopupNationality: "nationality",
    passportPopupNumber: "passportNumber",
    passportPopupBirth: "dateOfBirth",
    passportPopupExpiry: "passportExpiry",
    passportPopupCountry: "issuingCountry"
};

const explanations = {
    passport: [
        "PASSIN TARKASTUS",
        "Tarkista matkustajan henkilötiedot, kansalaisuus ja passin voimassaolo."
    ],
    ticket: [
        "LENTOLIPUN TARKASTUS",
        "Varmista, että lentolipun nimi vastaa passin nimeä ja tarkista määränpää."
    ],
    baggage: [
        "MATKATAVAROIDEN TARKASTUS",
        "Tutki matkatavarat ja tarkista, ettei mukana ole kiellettyjä tavaroita."
    ],
    cargo: [
        "RAHDIN TARKASTUS",
        "Tarkista ilmoitetut rahtitavarat ja niiden tiedot."
    ],
    documentScanner: [
        "ASIAKIRJASKANNERI",
        "Avaa matkustajan passi ja tarkista henkilötiedot sekä passin voimassaoloaika."
    ],
    baggageScanner: [
        "MATKATAVARASKANNERI",
        "Tutki matkustajan matkatavarat ja tarkista, mitä tavaroita laukussa on."
    ]
};

let passengers = [];
let dayPassengers = [];
let passenger = null;
let currentPassenger = 0;
let currentDay = 1;
let currentGameId = null;

let tutorialActive = false;
let tutorialCompleted = false;
let isTutorialDay = true;
let passengerDecided = false;

let approvedPassengers = 0;
let rejectedPassengers = 0;
let reputation = 0;
let money = 0;

function showPopup(title, text, buttonText = "SULJE") {
    el.tutorialTitle.textContent = title;
    el.tutorialText.textContent = text;
    el.tutorialContinue.textContent = buttonText;
    el.tutorialPopup.hidden = false;
}

function completeTutorial() {
    tutorialCompleted = true;

    showPopup(
        "OPASTUS SUORITETTU!",
        "Hienoa! Olet suorittanut perehdytyksen. Seuraavaksi pääset tarkastamaan oikeita matkustajia ja tekemään päätöksiä passien, matkatavaroiden ja lentolippujen perusteella.",
        "ALOITA PELI"
    );
}

function displayPassenger() {
    el.passengerName.textContent = passenger.name;
    el.nationality.textContent = passenger.nationality;
    el.ticketNumber.textContent = passenger.ticketNumber;
    el.ticketDate.textContent = formatDate(passenger.ticketDate);
    el.flightNumber.textContent = passenger.flightNumber;

    const destinationName = passenger.airportName || passenger.destination;
    const destinationDetails = [
        destinationName,
        passenger.airportCity,
        passenger.destinationCountry,
        `(${passenger.destination})`
    ].filter(Boolean);

    el.destination.textContent = destinationDetails.join(", ");

    el.passengerCounter.textContent =
        `${currentPassenger + 1}/${dayPassengers.length}`;
}

function displayItems(items, container, className) {
    container.innerHTML = (items || []).map(item => `
        <div class="${className}">
            <p><strong>${item[0]}</strong></p>
            <p>${item[1]}</p>
        </div>
    `).join("");
}

function displayBaggage() {
    displayItems(passenger.baggage, el.baggageItems, "baggage-item");
}

function displayCargo() {
    displayItems(passenger.cargo, el.cargoItems, "cargo-item");
}

function displayAllItems() {
    displayPassenger();
    displayBaggage();
    displayCargo();
}

function updateMoneyDisplay() {
    $("moneyDisplay").textContent = `RAHA: ${money} €`;
}

function formatDate(date) {
    if (!date) return "—";

    const parsedDate = new Date(date);

    if (isNaN(parsedDate.getTime())) return "—";

    return [
        String(parsedDate.getUTCDate()).padStart(2, "0"),
        String(parsedDate.getUTCMonth() + 1).padStart(2, "0"),
        parsedDate.getUTCFullYear()
    ].join(".");
}

function setScreen(screen) {
    [
        el.welcomeScreen,
        el.gameScreen,
        el.instructionsScreen,
        el.endDayScreen,
        el.tutorialScreen
    ].forEach(item => item.hidden = item !== screen);
}

function setHelpButtons(visible) {
    document.querySelectorAll(".help-button").forEach(button => {
        button.style.display = visible ? "" : "none";
    });
}

function resetInspection() {
    checklist.forEach(([check, message]) => {
        check.checked = false;
        message.textContent = "Odottaa tarkastusta...";
    });

    el.decisionMessage.textContent = "";
    passengerDecided = false;

    Object.keys(decisions).forEach(category => {
        decisions[category] = null;

        const [accept, reject] = decisionButtons[category];
        $(accept).classList.remove("selected");
        $(reject).classList.remove("selected");
    });

    el.passportPopup.classList.add("hidden");
    el.ticketPopup.classList.add("hidden");
}

function loadPassenger(index) {
    passenger = dayPassengers[index];

    if (!passenger) {
        alert("Matkustajia ei löytynyt.");
        return false;
    }

    currentPassenger = index;
    resetInspection();
    displayAllItems();
    return true;
}

function checkBaggage() {
    const forbiddenItems = [
        "Ase",
        "Varavirtalähde",
        "Matkalaturi"
    ];

    return !(passenger.baggage || []).some(item =>
        item[1] === "Kielletty tavara" ||
        forbiddenItems.includes(item[0])
    );
}

function checkPassport() {
    if (!passenger.passportExpiry) return false;

    const expiryDate = new Date(passenger.passportExpiry);

    if (isNaN(expiryDate.getTime())) return false;

    const today = new Date();

    const todayUTC = Date.UTC(
        today.getFullYear(),
        today.getMonth(),
        today.getDate()
    );

    const expiryUTC = Date.UTC(
        expiryDate.getUTCFullYear(),
        expiryDate.getUTCMonth(),
        expiryDate.getUTCDate()
    );

    return expiryUTC >= todayUTC;
}

function checkTicket() {
    if (!passenger.ticketDate) return false;

    const ticketDate = new Date(passenger.ticketDate);

    if (isNaN(ticketDate.getTime())) return false;

    const today = new Date();

    const todayUTC = Date.UTC(
        today.getFullYear(),
        today.getMonth(),
        today.getDate()
    );

    const ticketUTC = Date.UTC(
        ticketDate.getUTCFullYear(),
        ticketDate.getUTCMonth(),
        ticketDate.getUTCDate()
    );

    return passenger.ticketName === passenger.name &&
        Boolean(passenger.destination) &&
        ticketUTC >= todayUTC;
}

function checkPassenger() {
    return {
        baggage: decisions.baggage === checkBaggage(),
        passport: decisions.passport === checkPassport(),
        ticket: decisions.ticket === checkTicket()
    };
}

function allCategoriesDecided() {
    return Object.values(decisions).every(value => value !== null);
}

function calculateRewards(finalDecisionCorrect = true) {
    const results = checkPassenger();

    const points = Object.values(results).map(correct =>
        correct ? 3 : isTutorialDay ? 0 : -3
    );

    const decisionPoints = finalDecisionCorrect ? 0 : isTutorialDay ? 0 : -3;

    const totalPoints =
        points.reduce((sum, value) => sum + value, 0) + decisionPoints;

    const earnedMoney =
        points.every(value => value === 3) && finalDecisionCorrect ? 50 : 0;

    if (!tutorialActive) {
        reputation += totalPoints;
        money += earnedMoney;
        updateMoneyDisplay();
        saveGame();
    }

    return {
        baggagePoints: points[0],
        passportPoints: points[1],
        ticketPoints: points[2],
        totalPoints,
        earnedMoney
    };
}

function finishInspection(shouldApprove) {
    if (passengerDecided) {
        el.decisionMessage.textContent = "Päätös on jo tehty!";
        return;
    }

    if (checklist.some(([check]) => !check.checked)) {
        el.decisionMessage.textContent =
            "Suorita kaikki tarkastukset ensin!";
        return;
    }

    if (!allCategoriesDecided()) {
        el.decisionMessage.textContent =
            "Tee kaikki kolme kategoriapäätöstä ensin!";
        return;
    }

    const valid =
        checkBaggage() && checkPassport() && checkTicket();

    const finalDecisionCorrect = shouldApprove === valid;

    passengerDecided = true;

    const results = calculateRewards(finalDecisionCorrect);

    $("baggagePoints").textContent =
        `${results.baggagePoints > 0 ? "+" : ""}${results.baggagePoints}`;

    $("passportPoints").textContent =
        `${results.passportPoints > 0 ? "+" : ""}${results.passportPoints}`;

    $("ticketPoints").textContent =
        `${results.ticketPoints > 0 ? "+" : ""}${results.ticketPoints}`;

    $("totalPoints").textContent =
        `${results.totalPoints > 0 ? "+" : ""}${results.totalPoints}`;

    $("earnedMoney").textContent = `${results.earnedMoney} €`;

    $("resultPopup").classList.remove("hidden");

    if (!finalDecisionCorrect) {
        el.decisionMessage.textContent = shouldApprove
            ? "Matkustaja pitää hylätä! Päätöksestä -3 pistettä."
            : "Matkustaja voidaan hyväksyä! Päätöksestä -3 pistettä.";
    } else if (shouldApprove) {
        el.decisionMessage.textContent = "Matkustaja hyväksytty!";
        if (!tutorialActive) approvedPassengers++;
    } else {
        el.decisionMessage.textContent = "Matkustaja hylätty!";
        if (!tutorialActive) rejectedPassengers++;
    }
}

function mapPassengers(data) {
    return data.map(row => ({
        id: row.id,
        day: row.paiva,
        name: `${row.etunimi} ${row.sukunimi}`,
        issuingCountry: row.kansalaisuus,
        nationality: row.kansalaisuus,
        passportNumber: row.passin_numero,
        dateOfBirth: row.syntymaaika,
        passportExpiry: row.passi_vanhenee,
        ticketName: `${row.lippu_etunimi} ${row.lippu_sukunimi}`,
        ticketNumber: `TK${String(row.id).padStart(6, "0")}`,
        ticketDate: row.lippu_paiva,
        flightNumber: `AY${1000 + row.id}`,
        destination: row.lippu_kentta,
        airportName: row.lentokentan_nimi,
        airportCity: row.lentokentan_kaupunki,
        destinationCountry: row.maaranpaan_maa,
        baggage: row.baggage || [],
        cargo: row.cargo || []
    }));
}

async function fetchPassengers(gameId) {
    const response = await fetch(
        `http://localhost:5000/api/pelit/${gameId}/matkustajat`,
        { credentials: "include" }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.virhe || "Matkustajien hakeminen epäonnistui.");
    }

    passengers = mapPassengers(data);

    dayPassengers = passengers.filter(
        item => Number(item.day) === Number(currentDay)
    );

    let seed = (
        Number(gameId) * 12345 +
        Number(currentDay) * 67890
    ) >>> 0;

    function seededRandom() {
        seed = (seed * 1664525 + 1013904223) >>> 0;
        return seed / 4294967296;
    }

    for (let i = dayPassengers.length - 1; i > 0; i--) {
        const j = Math.floor(seededRandom() * (i + 1));
        [dayPassengers[i], dayPassengers[j]] =
            [dayPassengers[j], dayPassengers[i]];
    }
    if (!dayPassengers.length) {
        throw new Error("Tälle päivälle ei löytynyt matkustajia.");
    }
}

async function accountRequest(url) {
    const kayttajatunnus = el.accountUsername.value.trim();
    const salasana = el.accountPassword.value;

    if (!kayttajatunnus || !salasana) {
        el.accountMessage.textContent = "Täytä kaikki kentät.";
        return false;
    }

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            credentials: "include",
            body: JSON.stringify({ kayttajatunnus, salasana })
        });

        const data = await response.json();

        if (!response.ok) {
            el.accountMessage.textContent = data.virhe;
            return false;
        }

        el.accountMessage.textContent = data.viesti;
        return true;

    } catch (error) {
        el.accountMessage.textContent =
            "Yhteys palvelimeen epäonnistui.";
        return false;
    }
}

async function saveGame() {
    if (!currentGameId) return;

    try {
        const response = await fetch(
            `http://localhost:5000/api/pelit/${currentGameId}`,
            {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                credentials: "include",
                body: JSON.stringify({
                    raha: money,
                    maine: reputation,
                    paiva: currentDay,
                    nykyinen_matkustaja_id: passenger?.id ?? null
                })
            }
        );

        if (!response.ok) {
            const data = await response.json();
            console.error("Tallennus epäonnistui:", data);
        }

    } catch (error) {
        console.error("Yhteysvirhe tallennuksessa:", error);
    }
}

$("showPassport").addEventListener("click", function() {
    Object.entries(passportFields).forEach(([id, field]) => {
        const value = passenger[field];

        $(id).textContent =
            field === "dateOfBirth" || field === "passportExpiry"
                ? formatDate(value)
                : value || "—";
    });

    el.passportPopup.classList.remove("hidden");
});

$("closePassport").addEventListener("click", () => {
    el.passportPopup.classList.add("hidden");
});

$("showTicket").addEventListener("click", function() {
    $("ticketPassengerName").textContent = passenger.ticketName;
    $("ticketNumber").textContent = passenger.ticketNumber;
    $("ticketDate").textContent = formatDate(passenger.ticketDate);
    $("ticketFlightNumber").textContent = passenger.flightNumber;

    const destinationName = passenger.airportName || passenger.destination;
    const destinationDetails = [
        destinationName,
        passenger.airportCity,
        passenger.destinationCountry,
        `(${passenger.destination})`
    ].filter(Boolean);

    $("ticketDestination").textContent = destinationDetails.join(", ");

    el.ticketPopup.classList.remove("hidden");
});

$("closeTicket").addEventListener("click", () => {
    el.ticketPopup.classList.add("hidden");
});

$("showForbiddenItems").addEventListener("click", () => {
    el.forbiddenItemsPopup.hidden = false;
});

$("closeForbiddenItems").addEventListener("click", () => {
    el.forbiddenItemsPopup.hidden = true;
});

document.querySelectorAll(".help-button").forEach(button => {
    button.addEventListener("click", function() {
        const help = explanations[this.dataset.help];
        if (help) showPopup(help[0], help[1]);
    });
});

Object.entries(explanations).slice(0, 4).forEach(([category, help]) => {
    checks[category]?.addEventListener("change", function() {
        if (tutorialActive && this.checked) {
            showPopup(help[0], help[1], "OK");
        }
    });
});

checklist.forEach(([check, message, successText]) => {
    check.addEventListener("change", function() {
        message.textContent = this.checked
            ? successText
            : "Odottaa tarkastusta...";
    });
});

Object.entries(decisionButtons).forEach(([category, ids]) => {
    const [acceptId, rejectId] = ids;

    $(acceptId).addEventListener("click", function() {
        decisions[category] = true;
        this.classList.add("selected");
        $(rejectId).classList.remove("selected");
    });

    $(rejectId).addEventListener("click", function() {
        decisions[category] = false;
        this.classList.add("selected");
        $(acceptId).classList.remove("selected");
    });
});

$("approvePassenger").addEventListener("click", () => finishInspection(true));
$("rejectPassenger").addEventListener("click", () => finishInspection(false));

$("closeResultPopup").addEventListener("click", function() {
    $("resultPopup").classList.add("hidden");

    if (tutorialActive && passengerDecided) {
        completeTutorial();
    }
});
el.tutorialContinue.addEventListener("click", function() {
    el.tutorialPopup.hidden = true;

    if (!tutorialCompleted) return;

    tutorialCompleted = false;
    tutorialActive = false;
    isTutorialDay = false;

    if (loadPassenger(1)) {
        setHelpButtons(false);
    } else {
        setScreen(el.endDayScreen);
    }
});
$("startTutorial").addEventListener("click", function() {
    tutorialActive = true;

    loadPassenger(0);
    setHelpButtons(true);
    setScreen(el.gameScreen);
});

$("nextPassenger").addEventListener("click", function() {
    if (!passengerDecided) {
        el.decisionMessage.textContent = "Tee päätös ennen jatkamista!";
        return;
    }

    if (tutorialActive) {
        tutorialActive = false;
        isTutorialDay = false;
        loadPassenger(0);
        return;
    }

    if (currentPassenger < dayPassengers.length - 1) {
        loadPassenger(currentPassenger + 1);
        return;
    }

    setScreen(el.endDayScreen);

    $("approvedResult").textContent = approvedPassengers;
    $("rejectedResult").textContent = rejectedPassengers;
    $("totalResult").textContent =
        approvedPassengers + rejectedPassengers;
    $("moneyResult").textContent = money;
    $("reputationResult").textContent = reputation;
});

$("newGame").addEventListener("click", async function() {
    try {
        const response = await fetch("http://localhost:5000/api/pelit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            credentials: "include",
            body: JSON.stringify({
                nimi: el.accountUsername.value.trim()
            })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.virhe || "Pelin luominen epäonnistui.");
            return;
        }

        currentGameId = data.peli_id;
        currentDay = 1;

        await fetchPassengers(currentGameId);

        currentPassenger = 0;
        passenger = dayPassengers[0];

        tutorialActive = false;
        tutorialCompleted = false;
        isTutorialDay = true;

        approvedPassengers = 0;
        rejectedPassengers = 0;
        reputation = 0;
        money = 0;

        updateMoneyDisplay();
        resetInspection();
        displayAllItems();
        setHelpButtons(true);
        setScreen(el.tutorialScreen);

    } catch (error) {
        alert(error.message || "Yhteys palvelimeen epäonnistui.");
        console.error(error);
    }
});

$("continueGame").addEventListener("click", async function() {
    try {
        const response = await fetch("http://localhost:5000/api/pelit", {
            credentials: "include"
        });

        const saves = await response.json();

        if (!response.ok) {
            alert(saves.virhe || "Tallennusten hakeminen epäonnistui.");
            return;
        }

        if (!saves.length) {
            alert("Sinulla ei ole tallennettuja pelejä.");
            return;
        }

        const save = saves[0];
        currentGameId = save.id;

        const gameResponse = await fetch(
            `http://localhost:5000/api/pelit/${currentGameId}`,
            { credentials: "include" }
        );

        const game = await gameResponse.json();

        if (!gameResponse.ok) {
            alert(game.virhe || "Pelin lataaminen epäonnistui.");
            return;
        }

        money = game.raha;
        reputation = game.maine || 0;
        currentDay = game.paiva || 1;

        await fetchPassengers(currentGameId);

        currentPassenger = dayPassengers.findIndex(
            item => Number(item.id) === Number(game.nykyinen_matkustaja_id)
        );

        if (currentPassenger === -1) {
            currentPassenger = 0;
        }

        passenger = dayPassengers[currentPassenger];

        tutorialActive = false;
        tutorialCompleted = false;
        isTutorialDay = false;

        updateMoneyDisplay();
        resetInspection();
        displayAllItems();
        setHelpButtons(false);
        setScreen(el.gameScreen);

    } catch (error) {
        alert(error.message || "Yhteys palvelimeen epäonnistui.");
        console.error(error);
    }
});

$("registerButton").addEventListener("click", async () => {
    await accountRequest("http://localhost:5000/api/rekisteroidy");
});

$("loginButton").addEventListener("click", async function() {
    if (await accountRequest("http://localhost:5000/api/kirjaudu")) {
        el.accountScreen.hidden = true;
        el.welcomeScreen.hidden = false;
    }
});

$("instructions").addEventListener("click", () => {
    setScreen(el.instructionsScreen);
});

$("backToMenuFromInstructions").addEventListener("click", () => {
    setScreen(el.welcomeScreen);
});

$("returnToMenu").addEventListener("click", () => {
    setScreen(el.welcomeScreen);
});
