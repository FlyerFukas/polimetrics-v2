"""Her kural için yerel modele günlük dille örnek sorular yazdırır (doc2query yöntemi).

Çıktı rag/ornek_sorular.json dosyasına yazılır, yalnız aramada kullanılır, cevapta gösterilmez.
Model yalnız kuralın metnini görür, sınama sorularını görmez. Çalıştırma: python -m rag.ornek_uret
"""

from __future__ import annotations

import json
import os
import sys

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from .cevap import OLLAMA, YEREL_MODEL
from .katalog import ORNEK_YOLU, belgeler

ISTEM = """Aşağıdaki uyum kuralını bilmeyen küçük bir işletme sahibi, bu kuralın cevapladığı hangi soruları sorardı?
5 farklı soru yaz. Her soru günlük konuşma dilinde, kısa ve birbirinden farklı bir durumu anlatsın.
Kanun adı, kurum adı ve kuraldaki resmi terimleri kullanma; halkın kullandığı kelimeleri kullan.

Kural: {baslik}. {hukum}
Kime uygulanır: {kosul}"""


class Sorular(BaseModel):
    sorular: list[str] = Field(min_length=5, max_length=5)


def main() -> None:
    ad = os.environ.get("RAG_ORNEK_MODEL", YEREL_MODEL)
    model = ChatOllama(model=ad, base_url=OLLAMA, temperature=0, reasoning=False, num_ctx=2048, num_predict=400,
                       keep_alive="10m").with_structured_output(Sorular)
    kayit = json.loads(ORNEK_YOLU.read_text(encoding="utf-8")) if ORNEK_YOLU.exists() else {"model": ad, "sorular": {}}
    for i, b in enumerate(belgeler(), 1):
        if b.id in kayit["sorular"]:
            continue
        kayit["sorular"][b.id] = [s.strip() for s in model.invoke(ISTEM.format(**b.metadata)).sorular]
        ORNEK_YOLU.write_text(json.dumps(kayit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"{i}/143 {b.id}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
