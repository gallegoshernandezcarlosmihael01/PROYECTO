#include <Wire.h>

const int MPU_ADDR = 0x68; // Si no detecta, cambia a 0x69
int16_t AccX, AccY, AccZ, Tmp, GyrX, GyrY, GyrZ;

void setup() {
  Serial.begin(9600); // Mismo baudrate que tus scripts de Python
  Wire.begin(21, 22); // SDA = D21, SCL = D22
  
  // Despertar el MPU6050
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission(true);
  delay(100);
}

void loop() {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B); // Registro inicial de acelerómetro
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 14, true);

  AccX = Wire.read() << 8 | Wire.read();
  AccY = Wire.read() << 8 | Wire.read();
  AccZ = Wire.read() << 8 | Wire.read();
  Tmp  = Wire.read() << 8 | Wire.read();
  GyrX = Wire.read() << 8 | Wire.read();
  GyrY = Wire.read() << 8 | Wire.read();
  GyrZ = Wire.read() << 8 | Wire.read();

  // Formato exacto: 6 valores separados por coma
  Serial.print(AccX); Serial.print(",");
  Serial.print(AccY); Serial.print(",");
  Serial.print(AccZ); Serial.print(",");
  Serial.print(GyrX); Serial.print(",");
  Serial.print(GyrY); Serial.print(",");
  Serial.println(GyrZ);

  delay(20); // ~50 muestras por segundo (entrenamiento y respuesta rápidos)
}