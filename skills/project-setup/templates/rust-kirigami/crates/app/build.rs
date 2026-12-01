use cxx_qt_build::{CxxQtBuilder, QmlModule};

const QML_MODULE: &str = "{{qml_uri}}";

fn main() {
    CxxQtBuilder::new_qml_module(QmlModule::new(QML_MODULE).qml_files(["qml/Main.qml"]))
        .qt_module("Gui")
        .build();
}
