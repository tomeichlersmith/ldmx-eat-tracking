#include "Framework/EventProcessor.h"

class Zone0Skim : public framework::Analyzer {
 public:
  Zone0Skim(const std::string& name, framework::Process& p)
    : framework::Analyzer(name, p) {}
  ~Zone0Skim() override = default;
  void analyze(const framework::Event& event) override;
};

void Zone0Skim::analyze(const framework::Event& event) {
  const auto& energy_estimate{event.getObject<double>("EMEnergyEstimate", "")};
  const auto& leadtrk_momentum{event.getObject<double>("LeadTrackRecoMomentum", "")};

  if ((energy_estimate < 3000) and (leadtrk_momentum > 6000)) {
    setStorageHint(framework::HINT_SHOULD_KEEP);
  }
}

DECLARE_ANALYZER(Zone0Skim);
