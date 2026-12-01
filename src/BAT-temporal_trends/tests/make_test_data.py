"""Write the synthetic Darwin Core test inputs used by run_validation.sh.

Usage: python tests/make_test_data.py OUT_DIR

Writes OUT_DIR/synthetic_occurrence.csv (occurrence table, 2000-2017, six
species in two classes with a known winner, loser, gained and lost species, plus
noise rows that must be filtered out) and OUT_DIR/synthetic_event_dwca.zip (the
same records as an event-core Darwin Core Archive with an occurrence extension).
"""
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import make_records  # noqa: E402

DWC = "http://rs.tdwg.org/dwc/terms/"


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    occ = make_records()
    occ.to_csv(out / "synthetic_occurrence.csv", index=False)
    ev = occ[["eventID", "eventDate", "decimalLatitude", "decimalLongitude", "datasetID"]]
    oc = occ.drop(columns=["eventDate", "decimalLatitude", "decimalLongitude", "datasetID"])
    with zipfile.ZipFile(out / "synthetic_event_dwca.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("event.txt", ev.to_csv(sep="\t", index=False))
        z.writestr("occurrence.txt", oc.to_csv(sep="\t", index=False))
        ef = "".join(f'<field index="{i}" term="{DWC}{c}"/>' for i, c in enumerate(ev.columns))
        of = "".join(f'<field index="{i}" term="{DWC}{c}"/>' for i, c in enumerate(oc.columns))
        oi = list(oc.columns).index("eventID")
        # meta.xml must carry the escaped two-character "\t": XML turns a literal tab in an attribute into a space
        z.writestr("meta.xml", (
            f'<archive xmlns="http://rs.tdwg.org/dwc/text/"><core rowType="{DWC}Event" fieldsTerminatedBy="\\t" '
            f'ignoreHeaderLines="1"><files><location>event.txt</location></files><id index="0"/>{ef}</core>'
            f'<extension rowType="{DWC}Occurrence" fieldsTerminatedBy="\\t" ignoreHeaderLines="1"><files>'
            f'<location>occurrence.txt</location></files><coreid index="{oi}"/>{of}</extension></archive>'))
    print(f"wrote {len(occ)} rows to {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "test_data")
