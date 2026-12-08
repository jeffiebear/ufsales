document.addEventListener("DOMContentLoaded", () => {
    const info = odoo.session_info || {};
    if (info.original_uid && info.session_uid !== info.original_uid) {
        const banner = document.createElement("div");
        banner.className = "impersonation-banner";
        banner.innerHTML = `
            <div class="alert alert-danger text-center mb-0">
                ⚠️ You are currently impersonating another user.
                <a href="/stop-impersonation" class="btn btn-sm btn-warning ms-3">Stop Impersonating</a>
            </div>
        `;
        document.body.prepend(banner);
    }
});
