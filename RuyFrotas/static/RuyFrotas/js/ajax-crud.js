
document.addEventListener("DOMContentLoaded", () => {
    const modal = new bootstrap.Modal(document.getElementById("ajaxModal"));
    const modalContent = document.getElementById("ajaxModalContent");
    const toastContainer = document.getElementById("ajaxToastContainer");
    
    // Loading global
    const loading = document.getElementById("ajaxLoading");

    let requisicoesAtivas = 0;

    const mostrarLoading = () => {
        requisicoesAtivas++;

        loading?.classList.remove("d-none");
    };

    const esconderLoading = () => {
        requisicoesAtivas = Math.max(0, requisicoesAtivas - 1);

        if (requisicoesAtivas === 0) {
            loading?.classList.add("d-none");
        }
    };

    const executarComLoading = async (requisicao) => {
        mostrarLoading();

        try {
            return await requisicao();
        } finally {
            esconderLoading();
        }
    };
    const fetchComLoading = (...args) => {
        return executarComLoading(() => fetch(...args));
    };

    // Máscara automática de CPF
    document.addEventListener("input", (event) => {
        if (!event.target.matches("[data-cpf]")) return;

        const numeros = event.target.value.replace(/\D/g, "").slice(0, 11);

        let cpf = numeros;

        if (numeros.length > 9) {
            cpf = numeros.slice(0, 3) + "." +
                numeros.slice(3, 6) + "." +
                numeros.slice(6, 9) + "-" +
                numeros.slice(9, 11);
        } else if (numeros.length > 6) {
            cpf = numeros.slice(0, 3) + "." +
                numeros.slice(3, 6) + "." +
                numeros.slice(6);
        } else if (numeros.length > 3) {
            cpf = numeros.slice(0, 3) + "." +
                numeros.slice(3);
        }

        event.target.value = cpf;
    });

    // Máscara automática de celular
    document.addEventListener("input", (event) => {
        if (!event.target.matches("[data-cel]")) return;

        const campo = event.target;
        const numeros = campo.value.replace(/\D/g, "").slice(0, 11);

        let telefone = numeros;

        if (numeros.length > 10) {
            telefone = `(${numeros.slice(0, 2)}) ${numeros.slice(2, 7)}-${numeros.slice(7)}`;
        } else if (numeros.length > 6) {
            telefone = `(${numeros.slice(0, 2)}) ${numeros.slice(2, 6)}-${numeros.slice(6)}`;
        } else if (numeros.length > 2) {
            telefone = `(${numeros.slice(0, 2)}) ${numeros.slice(2)}`;
        } else if (numeros.length > 0) {
            telefone = `(${numeros}`;
        }

        campo.value = telefone;
    });
    // Exibir notificação
    const notificar = (mensagem, tipo = "success") => {
    const toast = document.createElement("div");

    toast.className = `toast border-0 bg-light text-dark shadow`;
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="bi bi-check-circle-fill text-success me-2"></i>
                ${mensagem}
            </div>
            <button class="btn-close me-2 m-auto"
                data-bs-dismiss="toast"></button>
        </div>
    `;

    toastContainer.appendChild(toast);

    const instancia = new bootstrap.Toast(toast, { delay: 3000 });
    toast.addEventListener("hidden.bs.toast", () => toast.remove());
    instancia.show();
};
    // Prévia da foto do motorista
    document.addEventListener("change", (event) => {
        if (!event.target.matches('input[name$="-foto"], input[name="foto"]')) return;

        const arquivo = event.target.files[0];
        if (!arquivo) return;

        const preview = event.target.closest(".modal-body").querySelector("#previewFoto");

        if (preview) {
            preview.src = URL.createObjectURL(arquivo);
        }
    });

    // Alterar status de solicitações
document.addEventListener("submit", async (event) => {
    const form = event.target.closest("[data-ajax-status]");
    if (!form) return;

    event.preventDefault();

    const resposta = await fetchComLoading(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: {
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json"
        }
    });

    const dados = await resposta.json();

    if (dados.success) {
        const lista = await fetch(form.dataset.listUrl, {
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        document.querySelector(form.dataset.listTarget).innerHTML =
            await lista.text();
    }
});

    // Abrir conteúdo no modal
    document.addEventListener("click", async (event) => {
        const link = event.target.closest("[data-ajax-modal]");
        if (!link) return;

        event.preventDefault();

        modalContent.innerHTML = `<div class="modal-body text-center">Carregando...</div>`;
        modal.show();

        const resposta = await fetch(link.href, {
            headers: { "X-Requested-With": "XMLHttpRequest" }
        });

        modalContent.innerHTML = await resposta.text();
        modalContent.querySelector(".modal-body")?.scrollTo(0, 0);
    });

    // Enviar formulários
    document.addEventListener("submit", async (event) => {
        const form = event.target.closest("[data-ajax-form]");
        if (!form) return;

        event.preventDefault();

        const resposta = await fetchComLoading(form.action, {
            method: "POST",
            body: new FormData(form),
            headers: {
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "application/json"
            }
        });

        const dados = await resposta.json();
        
        if (dados.success) {
            bootstrap.Modal.getInstance(
                form.closest(".modal")
            )?.hide();
            notificar(dados.message);

            if (form.dataset.listUrl && form.dataset.listTarget) {
                const lista = await fetch(form.dataset.listUrl, {
                    headers: {
                        "X-Requested-With": "XMLHttpRequest"
                    }
                });
                document.querySelector(form.dataset.listTarget).innerHTML =
                    await lista.text();
            }

            if (dados.redirect) window.location.href = dados.redirect;
        } else {
            modalContent.innerHTML = dados.html;
        }
    });

    
    // Excluir registros
    document.addEventListener("submit", async (event) => {
        const form = event.target.closest("[data-ajax-delete]");
        if (!form) return;

        event.preventDefault();

        const resposta = await fetchComLoading(form.action, {
            method: "POST",
            body: new FormData(form),
            headers: {
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "application/json"
            }
        });

        const dados = await resposta.json();

        if (dados.success) {
            const modalExclusao = form.closest(".modal");
            const instancia = bootstrap.Modal.getInstance(modalExclusao);

            modalExclusao.addEventListener("hidden.bs.modal", async () => {
                notificar(dados.message);

                if (form.dataset.listUrl && form.dataset.listTarget) {
                    const lista = await fetch(form.dataset.listUrl, {
                        headers: {
                            "X-Requested-With": "XMLHttpRequest"
                        }
                    });

                    document.querySelector(form.dataset.listTarget).innerHTML =
                        await lista.text();
                }
            }, { once: true });

            instancia.hide();

        } else {
            notificar(dados.message || "Não foi possível excluir.", "danger");
        }
    });

});
