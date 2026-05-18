<script>
    // Estado local nativo de svelte
    let selectedBrand = $state("uvm");
    let selectedEnv = $state("digital");

    let interactionId = $state("");
    let interactionData = $state();
    let isLoading = $state(false);
    let errorMessage = $state("");

    // Función auxiliar para no repetir código
    function limpiarPantalla() {
        interactionData = null;
        errorMessage = "";
        interactionId = "";
    }

    // Función para cambiar de marca
    function cambiarMarca(brand) {
        selectedBrand = brand;
        limpiarPantalla();
    }

    // Función para cambiar de ambiente
    function cambiarAmbiente(env) {
        selectedEnv = env;
        limpiarPantalla();
    }

    async function fetchInteraction() {
        if (!interactionId) return;

        isLoading = true;
        errorMessage = "";
        interactionData = null;

        try {
            const baseUrl = import.meta.env
                .VITE_BACKEND_URL;

            const urlSegura = `${baseUrl}/${selectedBrand}/${selectedEnv}/${interactionId}`;

            const response = await fetch(urlSegura);

            if (!response.ok) {
                const errorDetails = await response.json();
                throw new Error(
                    errorDetails.detail ||
                        "Fallo desconocido en el servidor",
                );
            }

            interactionData = await response.json();
        } catch (error) {
            errorMessage = error.message;
        } finally {
            isLoading = false;
        }
    }

    // Función para limpiar la hora que manda InConcert (ej. "2026-03-06 18:04:39.645" -> "18:04")
    function formatAuditTime(dateString) {
        if (!dateString || typeof dateString !== "string")
            return "";

        // 1. Separamos los milisegundos
        const fechaYHoraRaw = dateString.split(".")[0];

        // 2. Separamos la fecha de la hora
        const parts = fechaYHoraRaw.split(" ");

        if (parts.length > 1) {
            const fechaParts = parts[0].split("-");
            const hora = parts[1];

            // 3. Retornamos en formato Dia/Mes/Aio Hora:Minuto:Segundo
            return `${fechaParts[2]}/${fechaParts[1]}/${fechaParts[0]} ${hora}`;
        }
        return fechaYHoraRaw;
    }

    // Traduce las acciones del sistema
    function translateAction(action) {
        const dictionary = {
            CREATED: "Interacción Creada",
            WAITING: "En Espera",
            LOCKED: "Asignada",
            TAKEN: "Tomada para Atención",
            FINISHED: "Interacción Finalizada",
        };
        return dictionary[action] || action;
    }
</script>

<svelte:head>
    <style>
        body {
            background-color: #f8fafc;
            background-size: 25px 25px;
            margin: 0;
            min-height: 100vh;
            color: #334155;
        }
    </style>
</svelte:head>

<main class="admin-dashboard">
    <header class="dashboard-header">
        <div class="title-wrapper">
            <h1>Visor de Interacciones</h1>
        </div>
    </header>

    <div class="control-panel">
        <div class="brand-selector">
            <button
                class="brand-btn {selectedBrand === 'uvm' ?
                    'active'
                :   ''}"
                onclick={() => cambiarMarca("uvm")}
            >
                UVM
            </button>
            <button
                class="brand-btn {(
                    selectedBrand === 'unitec'
                ) ?
                    'active'
                :   ''}"
                onclick={() => cambiarMarca("unitec")}
            >
                UNITEC
            </button>
        </div>

        <div class="env-selector">
            <span class="env-label">Ambiente:</span>
            <button
                class="env-btn {selectedEnv === 'digital' ?
                    'active'
                :   ''}"
                onclick={() => cambiarAmbiente("digital")}
            >
                📱Canales Digitales
            </button>
            <button
                class="env-btn {selectedEnv === 'dialer' ?
                    'active'
                :   ''}"
                onclick={() => cambiarAmbiente("dialer")}
            >
                📞 Dialer (Telefonía)
            </button>
        </div>

        <div class="search-module">
            <div class="search-bar">
                <svg
                    class="search-icon"
                    xmlns="http://www.w3.org/2000/svg"
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    ><circle cx="11" cy="11" r="8"
                    ></circle><line
                        x1="21"
                        y1="21"
                        x2="16.65"
                        y2="16.65"
                    ></line></svg
                >
                <input
                    type="text"
                    bind:value={interactionId}
                    placeholder="Pegue el ID de la interacción aquí..."
                    spellcheck="false"
                />
            </div>
            <button
                class="primary-btn"
                onclick={fetchInteraction}
                disabled={isLoading}
            >
                {#if isLoading}
                    Buscando...
                {:else}
                    Buscar Registro
                {/if}
            </button>
        </div>
    </div>

    {#if errorMessage}
        <div class="error-alert">
            <svg
                class="alert-icon"
                xmlns="http://www.w3.org/2000/svg"
                width="20"
                height="20"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                ><circle cx="12" cy="12" r="10"
                ></circle><line
                    x1="12"
                    y1="8"
                    x2="12"
                    y2="12"
                ></line><line
                    x1="12"
                    y1="16"
                    x2="12.01"
                    y2="16"
                ></line></svg
            >
            <p>
                <strong>Error de consulta:</strong>
                {errorMessage}
            </p>
        </div>
    {/if}

    {#if interactionData && interactionData.interaction}
        <section class="dashboard-card">
            <div class="card-header">
                <h2>Trazabilidad de la Interacción</h2>
                <span class="badge gray"
                    >ID: {interactionId.substring(
                        0,
                        8,
                    )}...</span
                >
            </div>
            <div class="card-body">
                <div class="timeline-container">
                    {#each interactionData.interaction.steps as step}
                        <div class="timeline-step">
                            <div class="step-indicator">
                                <div class="dot"></div>
                                <div class="line"></div>
                            </div>
                            <div class="step-content">
                                <span class="step-time"
                                    >{formatAuditTime(
                                        step.timestamp,
                                    )}</span
                                >
                                <h3 class="step-action">
                                    {translateAction(
                                        step.action,
                                    )}
                                </h3>

                                {#if step.attention_level}
                                    <div class="step-tag">
                                        <strong
                                            >Nivel:</strong
                                        >
                                        {step
                                            .attention_level
                                            .name}
                                    </div>
                                {/if}

                                {#if step.agent}
                                    <div
                                        class="step-detail"
                                    >
                                        <svg
                                            class="agent-icon"
                                            xmlns="http://www.w3.org/2000/svg"
                                            width="16"
                                            height="16"
                                            viewBox="0 0 24 24"
                                            fill="none"
                                            stroke="currentColor"
                                            stroke-width="2"
                                            stroke-linecap="round"
                                            stroke-linejoin="round"
                                            ><path
                                                d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"
                                            ></path><circle
                                                cx="12"
                                                cy="7"
                                                r="4"
                                            ></circle></svg
                                        >
                                        <strong
                                            >Agente
                                            Asignado:</strong
                                        >
                                        {step.agent.split(
                                            "@",
                                        )[0]}
                                    </div>
                                {/if}

                                {#if step.wrapupData}
                                    <div class="wrapup-box">
                                        <h4>
                                            Detalle de
                                            Tipificación
                                        </h4>
                                        <div
                                            class="wrapup-grid"
                                        >
                                            <div
                                                class="wrapup-item"
                                            >
                                                <span
                                                    class="label"
                                                    >Clasificación:</span
                                                >
                                                <span
                                                    class="value"
                                                    >{step
                                                        .wrapupData
                                                        .name}</span
                                                >
                                            </div>
                                            <div
                                                class="wrapup-item"
                                            >
                                                <span
                                                    class="label"
                                                    >Comentario:</span
                                                >
                                                <span
                                                    class="value"
                                                    >"{step
                                                        .wrapupData
                                                        .comment}"</span
                                                >
                                            </div>
                                            <div
                                                class="wrapup-item full-width"
                                            >
                                                <span
                                                    class="label"
                                                    >Ruta
                                                    del
                                                    sistema:</span
                                                >
                                                <span
                                                    class="value code"
                                                    >{step.wrapupData.treePath.join(
                                                        " > ",
                                                    )}</span
                                                >
                                            </div>
                                        </div>
                                    </div>
                                {/if}
                            </div>
                        </div>
                    {/each}
                </div>
            </div>
        </section>

        <section class="dashboard-card">
            <div class="card-header">
                <h2>Transcripción de la Conversación</h2>
                <span class="badge green">Finalizado</span>
            </div>

            <div class="chat-screen">
                <div class="chat-participant-info">
                    Cliente: <strong
                        >{interactionData.interaction
                            .properties.contactName ||
                            "Desconocido"}</strong
                    >
                </div>

                {#each interactionData.interaction.events as event}
                    {#if event.message && event.message.text}
                        <div
                            class="message-row {(
                                event.creator === 'agent'
                            ) ?
                                'is-agent'
                            :   'is-contact'}"
                        >
                            <div class="bubble">
                                <div class="sender-name">
                                    {(
                                        event.creator ===
                                        "agent"
                                    ) ?
                                        event.agent ?
                                            event.agent.split(
                                                "@",
                                            )[0]
                                        :   "Sistema / Automático"
                                    :   interactionData
                                            .interaction
                                            .properties
                                            ?.contactName ||
                                        "Cliente"}
                                </div>
                                <p class="text">
                                    {event.message.text}
                                </p>
                                <span class="time"
                                    >{formatAuditTime(
                                        event.timestamp,
                                    )}</span
                                >
                            </div>
                        </div>
                    {/if}
                {/each}
            </div>
        </section>
    {/if}
</main>

<style>
    /* PALETA CORPORATIVA / PROFESIONAL */
    :root {
        --primary-blue: #1e293b; /* Slate 800 */
        --accent-blue: #2563eb; /* Blue 600 */
        --accent-hover: #1d4ed8; /* Blue 700 */
        --bg-color: #f8fafc; /* Slate 50 */
        --card-bg: #ffffff;
        --text-main: #334155; /* Slate 700 */
        --text-muted: #64748b; /* Slate 500 */
        --border-color: #e2e8f0; /* Slate 200 */

        /* Colores de Chat */
        --agent-bubble: #eff6ff; /* Blue 50 */
        --agent-border: #bfdbfe; /* Blue 200 */
        --contact-bubble: #f1f5f9; /* Slate 100 */
        --contact-border: #cbd5e1; /* Slate 300 */
    }

    /* PANEL DE CONTROLES */
    .control-panel {
        background: var(--card-bg);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid var(--border-color);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 2rem;
    }

    /* SELECTOR DE MARCA (Nivel 1) */
    .brand-selector {
        display: flex;
        background: #e2e8f0; 
        border-radius: 8px;
        padding: 4px;
        margin-bottom: 1rem;
    }
    
    .brand-btn {
        flex: 1;
        padding: 0.7rem;
        border: none;
        background: transparent;
        color: #64748b; 
        font-weight: 600;
        font-size: 0.95rem;
        cursor: pointer;
        border-radius: 6px;
        transition: all 0.2s ease;
    }
    
    .brand-btn.active {
        background: #ffffff;
        color: var(--accent-blue);
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    /* SELECTOR DE AMBIENTE (Nivel 2) */
    .env-selector {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 1.5rem;
        padding-bottom: 1.5rem;
        border-bottom: 1px dashed var(--border-color);
    }

    .env-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-right: 0.5rem;
    }

    .env-btn {
        padding: 0.4rem 1rem;
        border: 1px solid var(--border-color);
        background: #f8fafc;
        color: var(--text-muted);
        font-size: 0.85rem;
        font-weight: 500;
        border-radius: 20px; /* Forma de píldora más pequeña */
        cursor: pointer;
        transition: all 0.2s;
    }

    .env-btn:hover:not(.active) {
        background: #e2e8f0;
    }

    .env-btn.active {
        background: #eff6ff;
        color: var(--accent-hover);
        border-color: #bfdbfe;
        font-weight: 600;
    }

    .admin-dashboard {
        font-family:
            system-ui,
            -apple-system,
            BlinkMacSystemFont,
            "Segoe UI",
            Roboto,
            sans-serif;
        max-width: 900px;
        margin: 2rem auto;
        padding: 0 1.5rem;
    }

    /* CABECERA */
    .dashboard-header {
        margin-bottom: 2rem;
        border-bottom: 1px solid var(--border-color);
        padding-bottom: 1rem;
    }
    .dashboard-header h1 {
        font-size: 1.8rem;
        margin: 0;
        color: var(--primary-blue);
        font-weight: 700;
    }
    .dashboard-header p {
        margin: 0.2rem 0 0 0;
        font-size: 1rem;
        color: var(--text-muted);
    }

    /* BUSCADOR */
    .search-module { 
        display: flex; 
        gap: 1rem; 
    }
    .search-bar {
        flex: 1;
        display: flex;
        align-items: center;
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 0 1rem;
        transition:
            border-color 0.2s,
            box-shadow 0.2s;
    }
    .search-bar:focus-within {
        border-color: var(--accent-blue);
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
    }
    .search-icon {
        color: var(--text-muted);
        margin-right: 0.5rem;
    }

    input {
        flex: 1;
        border: none;
        background: transparent;
        padding: 0.8rem 0;
        font-size: 1rem;
        color: var(--text-main);
        outline: none;
    }
    input::placeholder {
        color: #94a3b8;
    }

    .primary-btn {
        background-color: var(--accent-blue);
        color: white;
        border: none;
        padding: 0.8rem 1.5rem;
        font-size: 1rem;
        font-weight: 500;
        border-radius: 8px;
        cursor: pointer;
        transition: background-color 0.2s;
    }
    .primary-btn:hover:not(:disabled) {
        background-color: var(--accent-hover);
    }
    .primary-btn:disabled {
        background-color: #93c5fd;
        cursor: not-allowed;
    }

    /* ALERTAS */
    .error-alert {
        display: flex;
        align-items: center;
        gap: 0.8rem;
        background-color: #fef2f2;
        color: #b91c1c;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 2rem;
        border-left: 4px solid #ef4444;
    }
    .alert-icon {
        color: #ef4444;
    }
    .error-alert p {
        margin: 0;
        font-size: 0.95rem;
    }

    /* TARJETAS GENERALES */
    .dashboard-card {
        background: var(--card-bg);
        border-radius: 12px;
        border: 1px solid var(--border-color);
        box-shadow:
            0 4px 6px -1px rgba(0, 0, 0, 0.05),
            0 2px 4px -1px rgba(0, 0, 0, 0.03);
        margin-bottom: 2rem;
        overflow: hidden;
        animation: slideIn 0.3s ease-out;
    }
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .card-header {
        background-color: #f8fafc;
        padding: 1.2rem 1.5rem;
        border-bottom: 1px solid var(--border-color);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .card-header h2 {
        margin: 0;
        font-size: 1.1rem;
        color: var(--primary-blue);
        font-weight: 600;
    }

    .badge {
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .badge.gray {
        background-color: #f1f5f9;
        color: #475569;
        border: 1px solid #cbd5e1;
    }
    .badge.green {
        background-color: #f0fdf4;
        color: #166534;
        border: 1px solid #bbf7d0;
    }

    /* LÍNEA DE TIEMPO */
    .card-body {
        padding: 2rem;
    }
    .timeline-step {
        display: flex;
        gap: 1.5rem;
        position: relative;
    }
    .step-indicator {
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    .dot {
        width: 14px;
        height: 14px;
        background-color: var(--accent-blue);
        border-radius: 50%;
        box-shadow: 0 0 0 3px #eff6ff;
        z-index: 2;
    }
    .line {
        width: 2px;
        flex: 1;
        background-color: var(--border-color);
        margin-top: 4px;
        margin-bottom: 4px;
        min-height: 30px;
    }
    .timeline-step:last-child .line {
        display: none;
    }

    .step-content {
        padding-bottom: 2rem;
        flex: 1;
    }
    .step-time {
        font-size: 0.85rem;
        color: var(--text-muted);
        display: block;
        margin-bottom: 0.2rem;
    }
    .step-action {
        margin: 0 0 0.5rem 0;
        font-size: 1.05rem;
        color: var(--primary-blue);
        font-weight: 600;
    }
    .step-detail {
        display: flex;
        align-items: center;
        gap: 0.4rem;
        font-size: 0.9rem;
        color: var(--text-main);
        margin-bottom: 0.4rem;
    }
    .agent-icon {
        color: var(--text-muted);
    }

    .step-tag {
        display: inline-block;
        background-color: #f1f5f9;
        color: #475569;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.8rem;
        border: 1px solid var(--border-color);
        margin-bottom: 0.5rem;
    }

    /* CAJA DE TIPIFICACIÓN */
    .wrapup-box {
        background-color: #f8fafc;
        border: 1px solid var(--border-color);
        padding: 1.2rem;
        border-radius: 8px;
        margin-top: 1rem;
    }
    .wrapup-box h4 {
        margin: 0 0 1rem 0;
        color: var(--primary-blue);
        font-size: 0.95rem;
    }
    .wrapup-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 1rem;
    }
    .wrapup-item {
        display: flex;
        flex-direction: column;
        gap: 0.2rem;
    }
    .wrapup-item.full-width {
        grid-column: 1 / -1;
    }
    .wrapup-item .label {
        font-size: 0.8rem;
        color: var(--text-muted);
        font-weight: 500;
        text-transform: uppercase;
    }
    .wrapup-item .value {
        font-size: 0.95rem;
        color: var(--text-main);
    }
    .wrapup-item .value.code {
        font-family: monospace;
        font-size: 0.85rem;
        background: #e2e8f0;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
    }

    /* CHAT PROFESIONAL */
    .chat-participant-info {
        text-align: center;
        font-size: 0.85rem;
        color: var(--text-muted);
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 1px dashed var(--border-color);
    }
    .chat-screen {
        padding: 1.5rem;
        max-height: 600px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 1rem;
        background-color: #fafafa;
    }

    .message-row {
        display: flex;
        width: 100%;
    }
    .message-row.is-agent {
        justify-content: flex-end;
    }
    .message-row.is-contact {
        justify-content: flex-start;
    }

    .bubble {
        max-width: 80%;
        padding: 0.8rem 1rem;
        position: relative;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }

    .is-agent .bubble {
        background-color: var(--agent-bubble);
        border: 1px solid var(--agent-border);
        border-bottom-right-radius: 2px;
    }
    .is-contact .bubble {
        background-color: var(--contact-bubble);
        border: 1px solid var(--contact-border);
        border-bottom-left-radius: 2px;
    }

    .sender-name {
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 0.2rem;
        text-transform: capitalize;
    }
    .is-agent .sender-name {
        color: var(--accent-hover);
    }
    .is-contact .sender-name {
        color: var(--text-muted);
    }

    .text {
        margin: 0;
        line-height: 1.5;
        font-size: 0.95rem;
        white-space: pre-wrap;
        color: var(--text-main);
    }
    .time {
        display: block;
        font-size: 0.7rem;
        color: var(--text-muted);
        text-align: right;
        margin-top: 0.4rem;
    }

    .chat-screen::-webkit-scrollbar {
        width: 8px;
    }
    .chat-screen::-webkit-scrollbar-track {
        background: transparent;
    }
    .chat-screen::-webkit-scrollbar-thumb {
        background: #cbd5e1;
        border-radius: 4px;
    }
    .chat-screen::-webkit-scrollbar-thumb:hover {
        background: #94a3b8;
    }

    /* SELECTOR DE MARCA */
    .brand-selector {
        display: flex;
        background: #e2e8f0; /* Slate 200 */
        border-radius: 8px;
        padding: 4px;
        margin-bottom: 1.5rem;
    }

    .brand-btn {
        flex: 1;
        padding: 0.6rem;
        border: none;
        background: transparent;
        color: #64748b; /* Slate 500 */
        font-weight: 600;
        font-size: 0.95rem;
        cursor: pointer;
        border-radius: 6px;
        transition: all 0.2s ease;
    }

    .brand-btn:hover:not(.active) {
        color: #334155;
    }

    .brand-btn.active {
        background: #ffffff;
        color: var(--accent-blue);
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
</style>
