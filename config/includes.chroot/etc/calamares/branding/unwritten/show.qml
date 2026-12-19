/* Unwritten OS installer slide, made by brand/installer.py. */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0b0b0d"
        }
        Image {
            id: slide
            source: "slide.png"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: slide.horizontalCenter
            anchors.top: slide.bottom
            text: qsTr("Unwritten OS is being written to your disk.<br/>"+
                  "The rest is automatic and takes a few minutes.")
            color: "#ececec"
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }
}
