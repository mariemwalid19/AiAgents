import threading, signal, sys, logging
from datetime import datetime
from message_broker import MessageBroker
from research_agent import ResearchAgent
from analysis_agent import AnalysisAgent
from innovation_agent import InnovationAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("rd_ecosystem.log")
    ]
)
log = logging.getLogger("Main")

class RDEcosystem:
    def __init__(self, fetch_interval=30, report_interval=60):
        self.broker = MessageBroker()
        self.research = ResearchAgent(self.broker, fetch_interval)
        self.analysis = AnalysisAgent(self.broker)
        self.innovation = InnovationAgent(self.broker, report_interval)
        self.threads = []
        self.running = False

    def start(self):
        if self.running:
            return
        self.running = True
        log.info("Starting R&D ecosystem…")
        for name, agent in [
            ("ResearchAgent", self.research),
            ("AnalysisAgent", self.analysis),
            ("InnovationAgent", self.innovation),
        ]:
            t = threading.Thread(target=agent.run, name=name, daemon=True)
            t.start()
            self.threads.append(t)
            log.info(f"{name} started")
        return True

    def stop(self):
        if not self.running:
            return
        log.info("Stopping all agents…")
        self.research.stop()
        self.analysis.stop()
        self.innovation.stop()
        self.running = False

    def wait(self):
        try:
            while self.running:
                signal.pause()
        except KeyboardInterrupt:
            self.stop()

def main(demo=False):
    eco = RDEcosystem(fetch_interval=15 if demo else 30,
                      report_interval=45 if demo else 60)
    eco.start()
    eco.wait()
    log.info("Goodbye!")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--demo", action="store_true", help="short demo")
    args = p.parse_args()
    main(demo=args.demo)