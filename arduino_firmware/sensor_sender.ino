#include <SPI.h>
#include <Ethernet.h>

byte mac[] = { 0xDE, 0xAD, 0xBE, 0xEF, 0xFE, 0xED };
IPAddress ip(192, 168, 1, 177);
IPAddress serverIP(192,168,0,58); // ЗАМЕНИТЕ на IP вашего ПК
int serverPort = 8888;

EthernetClient client;

void setup() {
  Serial.begin(9600);
  Ethernet.begin(mac, ip);
  delay(1000);
  Serial.print("IP: ");
  Serial.println(Ethernet.localIP());
}

void loop() {
  float temperature = random(200, 300) / 10.0;
  float humidity = random(400, 600) / 10.0;
  String data = "ARDUINO_001," + String(temperature) + "," + String(humidity);

  if (client.connect(serverIP, serverPort)) {
    client.println(data);
    client.stop();
    Serial.println("Sent: " + data);
  } else {
    Serial.println("Connection failed");
  }
  delay(5000);
}