{
    "name": "User Impersonation",
    # 1.1: website bar ("Viewing the site as ... / Stop impersonating") on every storefront page while
    # impersonating; depends on website for the website.layout inherit.
    "version": "1.1",
    "category": "Tools",
    "summary": "Allows admin to impersonate and stop impersonating any internal user",
    "author": "Parameter",
    "depends": ["base", "web", "website"],
    "data": [
        "views/res_users_view.xml",
        "views/website_banner.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "user_impersonation/static/src/js/impersonation_banner.js",
            "user_impersonation/static/src/css/impersonation_banner.css",
        ]
    },
    "installable": True,
    "application": False,
}
