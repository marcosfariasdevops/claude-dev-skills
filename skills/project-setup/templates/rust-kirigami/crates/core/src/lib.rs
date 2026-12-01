//! The app's logic, with no Qt: everything here is tested with plain `cargo test`.

/// The app's identity, shared by the window, the desktop file and the settings.
pub mod about {
    pub const NAME: &str = "{{name}}";
    pub const TITLE: &str = "{{title}}";
    pub const APP_ID: &str = "{{app_id}}";
}
