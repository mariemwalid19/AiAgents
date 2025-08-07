import time, logging, os
from datetime import datetime
from message_broker import Message, MessageBroker

log = logging.getLogger("InnovationAgent")

class InnovationAgent:
    def __init__(self, broker: MessageBroker, report_interval: int = 60):
        self.broker = broker
        self.interval = report_interval
        self.reports_dir = "reports"
        os.makedirs(self.reports_dir, exist_ok=True)
        self.running = False
        self.latest_summaries = []
        broker.register("InnovationAgent", self.handle_message)

    def run(self):
        self.running = True
        log.info(f"Reporting every {self.interval}s")
        count = 0
        while self.running:
            time.sleep(self.interval)
            count += 1
            self._make_report(count)

    def stop(self):
        self.running = False

    def handle_message(self, message: Message):
        if "summary" in message.content:
            self.latest_summaries.append(message.content["summary"])

    def get_status(self):
        return {"reports": len(os.listdir(self.reports_dir))}

    def _make_report(self, idx):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"rd_report_{idx:04d}_{ts}.md"
        path = os.path.join(self.reports_dir, filename)
        log.info(f"Writing report: {filename}")
        with open(path, "w") as f:
            f.write(f"# R&D Innovation Report #{idx}\n\n")
            for s in self.latest_summaries:
                f.write(f"- Entries fetched: {s['entry_count']}\n")
            f.write("\n*Generated on " + ts + "*\n")
        self.latest_summaries.clear()