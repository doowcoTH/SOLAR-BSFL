/* =========================================
   SUPABASE CONNECTION
========================================= */

const SUPABASE_URL = "https://cygifbzkiybeehjyrgyp.supabase.co";

// USE YOUR SUPABASE PUBLISHABLE KEY, NOT sb_secret
const SUPABASE_KEY = "sb_publishable_B71phFzvfcpzSO1Bvb8j6A_2LHoVx5m";

const supabaseClient = window.supabase.createClient(
    SUPABASE_URL,
    SUPABASE_KEY
);

let cloudConnected = false;


/* =========================================
   DEFAULT CONFIGURATION
========================================= */

const DEFAULT_CONFIG = {
    outputs: {
        low: 15,
        moderate: 50,
        high: 90
    },

    fanActivation: 35,
    mistThreshold: 35,

    rules: [
        { temp: "Low", moisture: "Dry", output: "Low" },
        { temp: "Low", moisture: "Optimal", output: "Low" },
        { temp: "Low", moisture: "Wet", output: "Low" },

        { temp: "Optimal", moisture: "Dry", output: "Low" },
        { temp: "Optimal", moisture: "Optimal", output: "Low" },
        { temp: "Optimal", moisture: "Wet", output: "Moderate" },

        { temp: "High", moisture: "Dry", output: "Moderate" },
        { temp: "High", moisture: "Optimal", output: "High" },
        { temp: "High", moisture: "Wet", output: "High" }
    ]
};

let config = structuredClone(DEFAULT_CONFIG);


/* =========================================
   LOAD CLOUD CONFIGURATION
========================================= */

async function loadCloudConfig() {

    try {

        const { data: settings, error: settingsError } =
            await supabaseClient
                .from("system_settings")
                .select("*")
                .eq("id", 1)
                .maybeSingle();

        if (settingsError) throw settingsError;

        const { data: rules, error: rulesError } =
            await supabaseClient
                .from("fuzzy_rules")
                .select("*")
                .order("rule_order", { ascending: true });

        if (rulesError) throw rulesError;

        if (settings) {

            config.outputs.low = Number(settings.low_output);
            config.outputs.moderate = Number(settings.moderate_output);
            config.outputs.high = Number(settings.high_output);

            config.fanActivation = Number(settings.fan_activation);
            config.mistThreshold = Number(settings.mist_threshold);
        }

        if (rules && rules.length > 0) {

            config.rules = rules.map(rule => ({
                temp: rule.temperature_label,
                moisture: rule.moisture_label,
                output: rule.fan_output
            }));
        }

        cloudConnected = true;

        console.log("Supabase configuration loaded.");

        return true;

    } catch (error) {

        cloudConnected = false;

        console.error("Cloud configuration loading failed:", error);

        return false;
    }
}


/* =========================================
   SAVE CLOUD CONFIGURATION
========================================= */

async function saveCloudConfig() {

    try {

        const settingsData = {
            id: 1,
            low_output: config.outputs.low,
            moderate_output: config.outputs.moderate,
            high_output: config.outputs.high,
            fan_activation: config.fanActivation,
            mist_threshold: config.mistThreshold,
            updated_at: new Date().toISOString()
        };

        const { error: settingsError } = await supabaseClient
            .from("system_settings")
            .upsert(settingsData);

        if (settingsError) throw settingsError;


        /* DELETE OLD RULES */

        const { error: deleteError } = await supabaseClient
            .from("fuzzy_rules")
            .delete()
            .gte("id", 0);

        if (deleteError) throw deleteError;


        /* INSERT UPDATED RULES */

        const rulesData = config.rules.map((rule, index) => ({
            temperature_label: rule.temp,
            moisture_label: rule.moisture,
            fan_output: rule.output,
            rule_order: index + 1
        }));

        const { error: insertError } = await supabaseClient
            .from("fuzzy_rules")
            .insert(rulesData);

        if (insertError) throw insertError;

        console.log("Cloud configuration saved.");

        return true;

    } catch (error) {

        console.error("Cloud configuration saving failed:", error);

        alert(
            "Unable to save configuration:\n" +
            (error.message || JSON.stringify(error))
        );

        return false;
    }
}


/* =========================================
   SAVE SIMULATION HISTORY
========================================= */

async function saveCloudHistory(record) {

    try {

        /* SENSOR READINGS */

        const { error: sensorError } = await supabaseClient
            .from("sensor_readings")
            .insert({
                temperature: record.temp,
                moisture: record.moisture,
                solar_voltage: record.solar,
                battery_percent: record.battery
            });

        if (sensorError) throw sensorError;


        /* SIMULATION HISTORY */

        const { error: historyError } = await supabaseClient
            .from("simulation_history")
            .insert({
                temperature: record.temp,
                moisture: record.moisture,
                solar_voltage: record.solar,
                battery_percent: record.battery,
                fan_status: record.fan,
                mist_status: record.mist,
                fan_output: Number(record.output)
            });

        if (historyError) throw historyError;


        /* RELAY LOGS */

        const { error: relayError } = await supabaseClient
            .from("relay_logs")
            .insert({
                fan_status: record.fan,
                mist_status: record.mist,
                fan_output: Number(record.output)
            });

        if (relayError) throw relayError;

        console.log("All simulation records saved.");

        return true;

    } catch (error) {

        console.error("SUPABASE SAVE ERROR:", error);

        alert(
            "Supabase history error:\n" +
            (error.message || JSON.stringify(error))
        );

        return false;
    }
}


/* =========================================
   LOAD CLOUD HISTORY
========================================= */

async function loadCloudHistory() {

    try {

        const { data, error } = await supabaseClient
            .from("simulation_history")
            .select("*")
            .order("recorded_at", { ascending: false })
            .limit(100);

        if (error) throw error;

        const table = document.getElementById("historyTable");

        if (!table) return;

        table.innerHTML = "";

        data.forEach(record => {

            const tr = document.createElement("tr");

            const values = [
                record.recorded_at
                    ? new Date(record.recorded_at).toLocaleString()
                    : "--",
                record.temperature + "°C",
                record.moisture + "%",
                record.fan_status,
                record.mist_status,
                record.fan_output + "%"
            ];

            values.forEach(value => {

                const td = document.createElement("td");

                td.textContent = value;

                tr.appendChild(td);
            });

            table.appendChild(tr);
        });

        console.log("Cloud history loaded.");

    } catch (error) {

        console.error("Cloud history loading failed:", error);
    }
}


/* =========================================
   NAVIGATION
========================================= */

const navButtons = document.querySelectorAll(".nav-btn");

navButtons.forEach(button => {

    button.addEventListener("click", () => {

        const page = button.dataset.page;

        document.querySelectorAll(".page").forEach(section => {
            section.classList.remove("active");
        });

        const selectedPage = document.getElementById(page);

        if (selectedPage) {
            selectedPage.classList.add("active");
        }

        navButtons.forEach(btn => btn.classList.remove("active"));

        button.classList.add("active");

        const titles = {
            dashboard: "Dashboard",
            simulation: "Simulation",
            relay: "Relay Monitoring",
            lcd: "LCD Display",
            history: "History",
            settings: "Settings / Fuzzy Logic Rules"
        };

        document.getElementById("pageTitle").textContent =
            titles[page] || page;

        if (page === "settings") {
            renderRules();
            loadSettingsInputs();
        }

        if (page === "history") {
            loadCloudHistory();
        }
    });
});


/* =========================================
   FUZZY MEMBERSHIP FUNCTIONS
========================================= */

function triangular(x, a, b, c) {

    if (x < a || x > c) return 0;

    if (x === b) return 1;

    if (x < b) {
        if (b === a) return 1;
        return (x - a) / (b - a);
    }

    if (c === b) return 1;

    return (c - x) / (c - b);
}


function temperatureMembership(temp) {

    return {
        Low: triangular(temp, 15, 25, 32),
        Optimal: triangular(temp, 28, 35, 42),
        High: triangular(temp, 38, 45, 55)
    };
}


function moistureMembership(moisture) {

    return {
        Dry: triangular(moisture, 0, 25, 45),
        Optimal: triangular(moisture, 35, 55, 75),
        Wet: triangular(moisture, 65, 85, 100)
    };
}


/* =========================================
   FUZZY RULE EVALUATION
========================================= */

function evaluateFuzzy(temp, moisture) {

    const tMembership = temperatureMembership(temp);
    const mMembership = moistureMembership(moisture);

    let weightedTotal = 0;
    let totalWeight = 0;

    const activeRules = [];

    config.rules.forEach((rule, index) => {

        const tValue = tMembership[rule.temp] ?? 0;
        const mValue = mMembership[rule.moisture] ?? 0;

        const activation = Math.min(tValue, mValue);

        if (activation > 0) {

            const outputValue =
                config.outputs[rule.output.toLowerCase()] ?? 0;

            weightedTotal += activation * outputValue;
            totalWeight += activation;

            activeRules.push({
                index: index + 1,
                temp: rule.temp,
                moisture: rule.moisture,
                output: rule.output,
                activation
            });
        }
    });

    let output = 0;

    if (totalWeight > 0) {
        output = weightedTotal / totalWeight;
    }

    return {
        output,
        activeRules
    };
}


/* =========================================
   SIMULATION
========================================= */

async function runSimulation(saveRecord = true) {

    const temp = Number(document.getElementById("temp").value);
    const moisture = Number(document.getElementById("moisture").value);
    const solar = Number(document.getElementById("solar").value);
    const battery = Number(document.getElementById("battery").value);


    /* INPUT VALIDATION */

    if (
        !Number.isFinite(temp) ||
        !Number.isFinite(moisture) ||
        !Number.isFinite(solar) ||
        !Number.isFinite(battery)
    ) {
        alert("Please enter valid sensor values.");
        return;
    }

    if (temp < 15 || temp > 55) {
        alert("Temperature must be between 15 and 55°C.");
        return;
    }

    if (moisture < 0 || moisture > 100) {
        alert("Moisture must be between 0 and 100%.");
        return;
    }

    if (solar < 0 || solar > 30) {
        alert("Solar voltage must be between 0 and 30V.");
        return;
    }

    if (battery < 0 || battery > 100) {
        alert("Battery must be between 0 and 100%.");
        return;
    }


    /* FUZZY CALCULATION */

    const fuzzy = evaluateFuzzy(temp, moisture);

    const output = fuzzy.output;

    const fanOn = output >= config.fanActivation;

    const mistOn = moisture < config.mistThreshold;

    const fanLevel =
        output >= config.outputs.high ? "HIGH" :
        output >= config.outputs.moderate ? "MODERATE" :
        "LOW";


    /* SENSOR CARDS */

    document.getElementById("temperatureDisplay").textContent =
        temp.toFixed(1) + "°C";

    document.getElementById("moistureDisplay").textContent =
        moisture + "%";

    document.getElementById("solarDisplay").textContent =
        solar.toFixed(1) + " V";

    document.getElementById("batteryDisplay").textContent =
        battery + "%";


    /* FUZZY OUTPUT */

    document.getElementById("fuzzyOutput").textContent =
        output.toFixed(1) + "%";

    document.getElementById("dashboardOutput").textContent =
        output.toFixed(1) + "%";

    document.getElementById("fanRecommendation").textContent =
        "Fan level: " + fanLevel;


    /* MOISTURE ASSESSMENT */

    const moistureState =
        moisture < config.mistThreshold
            ? "DRY"
            : "THRESHOLD MET";

    document.getElementById("moistureAssessment").textContent =
        moistureState;

    document.getElementById("mistRecommendation").textContent =
        mistOn
            ? "Misting recommended based on configured threshold."
            : "Misting is not required based on configured threshold.";


    /* RELAY STATES */

    const fanStatus = document.getElementById("fanStatus");
    const mistStatus = document.getElementById("mistStatus");

    fanStatus.textContent = fanOn ? "ON" : "OFF";

    fanStatus.className =
        "relay-status " + (fanOn ? "on" : "off");

    mistStatus.textContent = mistOn ? "ON" : "OFF";

    mistStatus.className =
        "relay-status " + (mistOn ? "on" : "off");


    /* RELAY DESCRIPTIONS */

    document.getElementById("fanDesc").textContent =
        fanOn
            ? "Fan activated by fuzzy output."
            : "Fan inactive based on configured activation threshold.";

    document.getElementById("mistDesc").textContent =
        mistOn
            ? "Misting activated by moisture threshold."
            : "Misting inactive.";


    /* DASHBOARD RELAY DISPLAY */

    document.getElementById("dashboardFan").textContent =
        fanOn ? "ON" : "OFF";

    document.getElementById("dashboardMist").textContent =
        mistOn ? "ON" : "OFF";


    /* ACTIVE RULES */

    renderActiveRules(fuzzy.activeRules);


    /* LCD */

    document.getElementById("lcd1").textContent =
        `T:${temp.toFixed(1)}C M:${moisture}%`;

    document.getElementById("lcd2").textContent =
        `F:${fanOn ? fanLevel : "OFF"} M:${mistOn ? "ON" : "OFF"}`;


    /* DASHBOARD RECOMMENDATION */

    const recommendation = [];

    recommendation.push(
        fanOn
            ? `Ventilation recommended (${fanLevel}).`
            : "Ventilation fan is inactive."
    );

    recommendation.push(
        mistOn
            ? "Substrate moisture is below the misting threshold."
            : "Substrate moisture is at or above the misting threshold."
    );

    recommendation.push(
        `Solar voltage: ${solar.toFixed(1)} V, Battery: ${battery}%.`
    );

    document.getElementById("recommendation").textContent =
        recommendation.join(" ");


    /* =========================================
       CLOUD HISTORY
    ========================================= */

    if (saveRecord) {

        const record = {
            temp,
            moisture,
            solar,
            battery,
            fan: fanOn ? "ON" : "OFF",
            mist: mistOn ? "ON" : "OFF",
            output: output.toFixed(1)
        };

        const saved = await saveCloudHistory(record);

        if (saved) {
            await loadCloudHistory();
        }
    }
}


/* =========================================
   ACTIVE RULE DISPLAY
========================================= */

function renderActiveRules(activeRules) {

    const container = document.getElementById("activeRules");

    container.innerHTML = "";

    if (activeRules.length === 0) {

        container.textContent = "No rules activated.";

        return;
    }

    activeRules.forEach(rule => {

        const div = document.createElement("div");

        div.className = "rule-activation active";

        div.textContent =
            `R${rule.index}: IF Temperature is ${rule.temp} ` +
            `AND Moisture is ${rule.moisture} ` +
            `THEN Fan is ${rule.output} ` +
            `(Activation: ${(rule.activation * 100).toFixed(1)}%)`;

        container.appendChild(div);
    });
}


/* =========================================
   RULE SETTINGS
========================================= */

function renderRules() {

    const table = document.getElementById("rulesTable");

    table.innerHTML = "";

    config.rules.forEach((rule, index) => {

        const tr = document.createElement("tr");

        tr.innerHTML = `
            <td>
                <select class="temp-select">
                    ${optionHTML(["Low", "Optimal", "High"], rule.temp)}
                </select>
            </td>

            <td>
                <select class="moisture-select">
                    ${optionHTML(["Dry", "Optimal", "Wet"], rule.moisture)}
                </select>
            </td>

            <td>
                <select class="output-select">
                    ${optionHTML(["Low", "Moderate", "High"], rule.output)}
                </select>
            </td>

            <td>
                <button class="rule-delete">Delete</button>
            </td>
        `;

        tr.querySelector(".temp-select").addEventListener("change", e => {
            config.rules[index].temp = e.target.value;
        });

        tr.querySelector(".moisture-select").addEventListener("change", e => {
            config.rules[index].moisture = e.target.value;
        });

        tr.querySelector(".output-select").addEventListener("change", e => {
            config.rules[index].output = e.target.value;
        });

        tr.querySelector(".rule-delete").addEventListener("click", () => {

            if (config.rules.length <= 1) {
                alert("At least one rule must remain.");
                return;
            }

            config.rules.splice(index, 1);

            renderRules();
        });

        table.appendChild(tr);
    });
}


function optionHTML(options, selected) {

    return options.map(option => {

        return `
            <option value="${option}" ${option === selected ? "selected" : ""}>
                ${option}
            </option>
        `;

    }).join("");
}


/* =========================================
   SETTINGS INPUTS
========================================= */

function loadSettingsInputs() {

    document.getElementById("lowOutput").value =
        config.outputs.low;

    document.getElementById("moderateOutput").value =
        config.outputs.moderate;

    document.getElementById("highOutput").value =
        config.outputs.high;

    document.getElementById("fanActivation").value =
        config.fanActivation;

    document.getElementById("mistThreshold").value =
        config.mistThreshold;

    updateMistDescription();
}


function readSettingsInputs() {

    const low = Number(document.getElementById("lowOutput").value);
    const moderate = Number(document.getElementById("moderateOutput").value);
    const high = Number(document.getElementById("highOutput").value);
    const activation = Number(document.getElementById("fanActivation").value);

    const values = [low, moderate, high, activation];

    if (values.some(value =>
        !Number.isFinite(value) || value < 0 || value > 100
    )) {

        alert("Fan output values must be between 0 and 100.");

        return false;
    }

    config.outputs.low = low;
    config.outputs.moderate = moderate;
    config.outputs.high = high;
    config.fanActivation = activation;

    return true;
}


/* =========================================
   ADD RULE
========================================= */

document.getElementById("addRuleButton")
    .addEventListener("click", () => {

        config.rules.push({
            temp: "Optimal",
            moisture: "Optimal",
            output: "Low"
        });

        renderRules();
    });


/* =========================================
   SAVE FUZZY RULES
========================================= */

document.getElementById("saveRulesButton")
    .addEventListener("click", async () => {

        if (!readSettingsInputs()) return;

        if (config.rules.length === 0) {

            alert("At least one fuzzy rule is required.");

            return;
        }

        const saved = await saveCloudConfig();

        if (saved) {

            alert("Fuzzy logic rules saved to Supabase!");

            await runSimulation(false);
        }
    });


/* =========================================
   RESET FUZZY RULES
========================================= */

document.getElementById("resetRulesButton")
    .addEventListener("click", async () => {

        const confirmed = confirm(
            "Reset all fuzzy rules and settings to default?"
        );

        if (!confirmed) return;

        config = structuredClone(DEFAULT_CONFIG);

        renderRules();
        loadSettingsInputs();

        const saved = await saveCloudConfig();

        if (saved) {

            alert("Default rules restored and saved to Supabase.");

            await runSimulation(false);
        }
    });


/* =========================================
   MISTING SETTINGS
========================================= */

document.getElementById("saveMistButton")
    .addEventListener("click", async () => {

        const threshold = Number(
            document.getElementById("mistThreshold").value
        );

        if (
            !Number.isFinite(threshold) ||
            threshold < 0 ||
            threshold > 100
        ) {

            alert("Misting threshold must be between 0 and 100.");

            return;
        }

        config.mistThreshold = threshold;

        if (!readSettingsInputs()) return;

        const saved = await saveCloudConfig();

        if (saved) {

            updateMistDescription();

            alert("Misting settings saved to Supabase!");

            await runSimulation(false);
        }
    });


function updateMistDescription() {

    document.getElementById("mistSettingDescription").textContent =
        `Misting relay will turn ON when moisture is below ` +
        `${config.mistThreshold}% and OFF when moisture is at or above ` +
        `${config.mistThreshold}%.`;
}


/* =========================================
   CLEAR CLOUD HISTORY
========================================= */

document.getElementById("clearHistoryButton")
    .addEventListener("click", async () => {

        if (!confirm("Clear all cloud simulation history?")) return;

        try {

            const { error } = await supabaseClient
                .from("simulation_history")
                .delete()
                .gte("id", 0);

            if (error) throw error;

            await loadCloudHistory();

            alert("Cloud simulation history cleared!");

        } catch (error) {

            console.error("Clear history error:", error);

            alert(
                "Failed to clear cloud history:\n" +
                (error.message || JSON.stringify(error))
            );
        }
    });


/* =========================================
   RESET SIMULATION INPUTS
========================================= */

document.getElementById("resetButton")
    .addEventListener("click", async () => {

        document.getElementById("temp").value = 38.5;
        document.getElementById("moisture").value = 82;
        document.getElementById("solar").value = 12.8;
        document.getElementById("battery").value = 78;

        await runSimulation();
    });


/* =========================================
   RUN SIMULATION BUTTON
========================================= */

document.getElementById("runButton")
    .addEventListener("click", runSimulation);


/* =========================================
   INITIALIZATION
========================================= */

async function initializeSystem() {

    console.log("Initializing SOLAR-BSFL...");

    const connected = await loadCloudConfig();

    renderRules();
    loadSettingsInputs();
    updateMistDescription();

    await loadCloudHistory();

    // Display current readings without saving a duplicate record.
    await runSimulation(false);

    if (connected) {
        console.log("SOLAR-BSFL connected to Supabase.");
    } else {
        console.warn("SOLAR-BSFL configuration could not load from cloud.");
    }
}

initializeSystem();