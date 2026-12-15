/* MrAnduvOS kurulum slaytları. Her slaytta Türkçe ve İngilizce; altta imza. */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    function nextSlide() { presentation.goToNextSlide(); }

    Timer {
        id: advanceTimer
        interval: 9000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: nextSlide()
    }

    component Yazi: Column {
        property string baslik: ""
        property string metin: ""
        property string baslikEn: ""
        property string metinEn: ""
        anchors.left: parent.left; anchors.leftMargin: 40
        anchors.bottom: parent.bottom; anchors.bottomMargin: 70
        width: parent.width - 80
        spacing: 8
        Text { text: baslik; color: "#FFFFFF"; font.pixelSize: 28; font.bold: true; font.family: "Inter" }
        Text { text: metin; color: "#C9D2E6"; font.pixelSize: 15; wrapMode: Text.WordWrap; width: parent.width; font.family: "Inter" }
        Text { text: baslikEn + " — " + metinEn; color: "#8A96B8"; font.pixelSize: 12; wrapMode: Text.WordWrap; width: parent.width; font.family: "Inter" }
    }

    component Imza: Row {
        anchors.bottom: parent.bottom; anchors.bottomMargin: 18
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 8
        Text { text: "Bir Mr. Anduv! yapımıdır."; color: "#8A96B8"; font.pixelSize: 12; font.family: "Inter" }
        Text { text: "·  1923"; color: "#FFCC00"; font.pixelSize: 12; font.bold: true; font.letterSpacing: 2; font.family: "Inter" }
    }

    Slide {
        Image { anchors.fill: parent; source: "slayt1.png"; fillMode: Image.PreserveAspectCrop }
        Image { source: "logo.png"; width: 120; height: 120; anchors.top: parent.top; anchors.topMargin: 40; anchors.horizontalCenter: parent.horizontalCenter }
        Yazi {
            baslik: "Hoş geldin"
            metin: "Kurulum birkaç dakika sürer. Bu sırada bilgisayarın senin için hazırlanıyor."
            baslikEn: "Welcome"
            metinEn: "Installing takes a few minutes while your computer is prepared."
        }
        Imza {}
    }
    Slide {
        Image { anchors.fill: parent; source: "slayt2.png"; fillMode: Image.PreserveAspectCrop }
        Yazi {
            baslik: "Claude hazır gelir"
            metin: "İlk açılışta internete bağlanınca Claude kendiliğinden kurulur: sohbet, Cowork ve Claude Code tek uygulamada."
            baslikEn: "Claude comes ready"
            metinEn: "Once online after the first boot, Claude installs itself."
        }
        Imza {}
    }
    Slide {
        Image { anchors.fill: parent; source: "slayt3.png"; fillMode: Image.PreserveAspectCrop }
        Yazi {
            baslik: "Oyun köşesi"
            metin: "Steam, Wine, Lutris ve Heroic tek tıkla. Mr. Anduv! oyunları karşılama ekranında."
            baslikEn: "Games corner"
            metinEn: "Steam, Wine, Lutris and Heroic in one click."
        }
        Imza {}
    }
}
