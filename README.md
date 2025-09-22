**Stručný popis:** Ide o interný systém na správu projektov s úlohami, dokumentmi a rolami, ktorý umožní nahrávať PDF/DOCX a viesť nad nimi AI chat, sumarizáciou a vyhľadávaním, pričom všetko môže bežať lokálne bez odosielania dát tretím stranám.

**Cieľ projektu**
Cieľom je prepojiť databázový projektový manažment s inteligentnou prácou s dokumentami tak, aby tím vedel v jednom nástroji plánovať, ukladať a priebežne vyťahovať kľúčové informácie z príloh cez kontextový chat. Systém má zvýšiť prehľad, skrátiť čas hľadania informácií a vytvoriť auditovateľné rozhodovanie s odkazmi na zdroje.

**Kľúčové funkcie**
* Projekty a úlohy: vytváranie projektov, kanban zoznamy, úlohy s termínmi, priradenie členov, komentáre, stav a priorita.
* Dokumenty: nahrávanie PDF/DOCX, automatická extrakcia textu, verzovanie, tagy,
* AI chat nad dokumentmi: Q&A s citáciami pasáží, sumarizácia dokumentu, vyhľadávanie pojmov,
* Práva a roly: admin, owner, advocate, koncipient, secretariat

**Architektúra**
* Frontend a Backend: Python (Flask) 
* Databáza: SQLite
* LLM a embeddingy: lokálne spúšťané modely (napr. cez Ollama)
