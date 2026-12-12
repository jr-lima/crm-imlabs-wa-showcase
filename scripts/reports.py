"""Report generation utilities"""
import json
import csv
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path


class ReportGenerator:
    """Generate reports in various formats"""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def _timestamp(self) -> str:
        return datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
    
    def save_json(self, data: Dict[str, Any], prefix: str = "report") -> Path:
        """Save report as JSON"""
        filename = f"{prefix}_{self._timestamp()}.json"
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return filepath
    
    def save_csv(self, data: List[Dict[str, Any]], prefix: str = "report") -> Path:
        """Save report as CSV"""
        if not data:
            return None
        
        filename = f"{prefix}_{self._timestamp()}.csv"
        filepath = self.output_dir / filename
        
        fieldnames = set()
        for row in data:
            fieldnames.update(row.keys())
        fieldnames = sorted(fieldnames)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        return filepath
    
    def generate_daily_report(
        self,
        crm_stats: Dict[str, Any],
        wa_stats: Dict[str, Any],
        connections: Dict[str, bool],
    ) -> Dict[str, Any]:
        """Generate structured daily report"""
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "connections": connections,
            "crm": crm_stats,
            "whatsapp": wa_stats,
        }
        return report


def print_report(report: Dict[str, Any]) -> None:
    """Pretty print report to console"""
    print("\n" + "=" * 50)
    print(f"📊 REPORT - {report.get('generated_at', 'N/A')}")
    print("=" * 50)
    
    for section, data in report.items():
        if section == "generated_at":
            continue
        print(f"\n  {section.upper()}:")
        if isinstance(data, dict):
            for k, v in data.items():
                print(f"    {k}: {v}")
        else:
            print(f"    {data}")


if __name__ == "__main__":
    # Demo
    generator = ReportGenerator()
    demo_report = generator.generate_daily_report(
        crm_stats={"stages": 6, "total_leads": 350},
        wa_stats={"state": "open", "instances": 3},
        connections={"crm": True, "whatsapp": True},
    )
    generator.save_json(demo_report, "daily")
    print_report(demo_report)
