"""Manifest of curated maternal health sources from WHO, UNICEF, CDC, NHS, etc."""

from dataclasses import dataclass
from pathlib import Path
from typing import List
import logging

logger = logging.getLogger(__name__)


@dataclass
class RagSource:
    """A single authoritative source document with caching paths."""
    id: str
    url: str
    title: str
    topic: str  # e.g. "postpartum_depression", "pregnancy_anxiety"
    language: str = "en"
    category: str = "maternal_health"
    origin: str = "static_manifest"  # "static_manifest", "extra_url", "local_file"
    
    @property
    def local_raw_path(self) -> str:
        """Path to cached raw HTML/PDF."""
        return f"backend/app/data/knowledge_base/raw/{self.id}.html"
    
    @property
    def local_text_path(self) -> str:
        """Path to cleaned text."""
        return f"backend/app/data/knowledge_base/cleaned/{self.id}.txt"


SOURCE_MANIFEST: List[RagSource] = [
    # WHO Sources
    RagSource(
        id="who_anc_guidelines",
        url="https://www.who.int/publications/i/item/9789241549912",
        title="WHO Antenatal Care Guidelines",
        topic="antenatal_care",
        language="en",
        category="antenatal_care"
    ),
    RagSource(
        id="who_maternal_mental_health",
        url="https://www.who.int/teams/mental-health-and-substance-use/maternal-mental-health",
        title="WHO Maternal Mental Health",
        topic="maternal_mental_health",
        language="en",
        category="maternal_mental_health"
    ),
    RagSource(
        id="who_maternal_health_overview",
        url="https://www.who.int/health-topics/maternal-health",
        title="WHO Maternal Health",
        topic="maternal_health",
        language="en",
        category="maternal_health"
    ),
    RagSource(
        id="who_postnatal_care",
        url="https://www.who.int/publications/i/item/9789241516761",
        title="WHO Postnatal Care Guidelines",
        topic="postnatal_care",
        language="en",
        category="postnatal_care"
    ),
    RagSource(
        id="who_mental_health_pregnancy",
        url="https://www.who.int/mental_health/maternal-child/maternal_mental_health/en/",
        title="WHO Mental Health and Pregnancy",
        topic="pregnancy_mental_health",
        language="en",
        category="pregnancy_mental_health"
    ),
    RagSource(
        id="who_nutrition_pregnancy",
        url="https://www.who.int/health-topics/nutrition",
        title="WHO Nutrition in Pregnancy",
        topic="pregnancy_nutrition",
    ),
    
    # UNICEF Sources
    RagSource(
        id="unicef_pregnancy_parenting",
        url="https://www.unicef.org/parenting/pregnancy",
        title="UNICEF Pregnancy & Parenting",
        topic="pregnancy_overview",
    ),
    RagSource(
        id="unicef_postbirth_selfcare",
        url="https://www.unicef.org/parenting/baby/caring-for-yourself-after-birth",
        title="UNICEF Caring for Yourself After Birth",
        topic="postpartum_selfcare",
    ),
    RagSource(
        id="unicef_newborn_care_essentials",
        url="https://www.unicef.org/parenting/baby/newborn-care-essentials",
        title="UNICEF Newborn Care Essentials",
        topic="newborn_care",
    ),
    RagSource(
        id="unicef_breastfeeding",
        url="https://www.unicef.org/parenting/food-nutrition/breastfeeding",
        title="UNICEF Breastfeeding Guide",
        topic="breastfeeding",
    ),
    RagSource(
        id="unicef_mental_health_parenting",
        url="https://www.unicef.org/parenting/mental-health",
        title="UNICEF Mental Health for Parents",
        topic="parental_mental_health",
    ),
    
    # CDC Sources
    RagSource(
        id="cdc_pregnancy_overview",
        url="https://www.cdc.gov/pregnancy/index.html",
        title="CDC Pregnancy Overview",
        topic="pregnancy_overview",
    ),
    RagSource(
        id="cdc_postpartum_depression",
        url="https://www.cdc.gov/reproductivehealth/depression/index.htm",
        title="CDC Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="cdc_pregnancy_complications",
        url="https://www.cdc.gov/reproductivehealth/maternalinfanthealth/pregnancy-complications.html",
        title="CDC Pregnancy Complications",
        topic="pregnancy_complications",
    ),
    RagSource(
        id="cdc_prenatal_care",
        url="https://www.cdc.gov/pregnancy/prenatal-care.html",
        title="CDC Prenatal Care",
        topic="prenatal_care",
    ),
    RagSource(
        id="cdc_infant_care",
        url="https://www.cdc.gov/parents/infants/index.html",
        title="CDC Infant Care",
        topic="infant_care",
    ),
    
    # NHS Sources
    RagSource(
        id="nhs_pregnancy_guide",
        url="https://www.nhs.uk/pregnancy/",
        title="NHS Pregnancy Guide",
        topic="pregnancy_overview",
    ),
    RagSource(
        id="nhs_mental_health_pregnancy",
        url="https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/feelings-and-symptoms/pregnancy-and-mental-health/",
        title="NHS Mental Health in Pregnancy",
        topic="pregnancy_mental_health",
    ),
    RagSource(
        id="nhs_postnatal_depression",
        url="https://www.nhs.uk/mental-health/conditions/post-natal-depression/overview/",
        title="NHS Postnatal Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="nhs_baby_care",
        url="https://www.nhs.uk/conditions/baby/",
        title="NHS Baby Care",
        topic="newborn_care",
    ),
    RagSource(
        id="nhs_breastfeeding",
        url="https://www.nhs.uk/conditions/baby/breastfeeding-and-bottle-feeding/",
        title="NHS Breastfeeding Guide",
        topic="breastfeeding",
    ),
    RagSource(
        id="nhs_labour_birth",
        url="https://www.nhs.uk/pregnancy/labour-and-birth/",
        title="NHS Labour and Birth",
        topic="labour_birth",
    ),
    
    # UNFPA Sources
    RagSource(
        id="unfpa_maternal_health",
        url="https://www.unfpa.org/maternal-health",
        title="UNFPA Maternal Health",
        topic="maternal_health",
    ),
    RagSource(
        id="unfpa_adolescent_pregnancy",
        url="https://www.unfpa.org/adolescent-pregnancy",
        title="UNFPA Adolescent Pregnancy",
        topic="adolescent_pregnancy",
    ),
    RagSource(
        id="unfpa_family_planning",
        url="https://www.unfpa.org/family-planning",
        title="UNFPA Family Planning",
        topic="family_planning",
    ),
    
    # Postpartum Support International
    RagSource(
        id="psi_postpartum_support",
        url="https://www.postpartum.net/",
        title="Postpartum Support International",
        topic="postpartum_support",
    ),
    RagSource(
        id="psi_getting_help",
        url="https://www.postpartum.net/get-help/",
        title="PSI Getting Help",
        topic="postpartum_help",
    ),
    
    # Mayo Clinic
    RagSource(
        id="mayo_ppd",
        url="https://www.mayoclinic.org/diseases-conditions/postpartum-depression/symptoms-causes/syc-20376617",
        title="Mayo Clinic Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="mayo_pregnancy_anxiety",
        url="https://www.mayoclinic.org/healthy-lifestyle/pregnancy-week-by-week/in-depth/pregnancy-and-anxiety/art-20543431",
        title="Mayo Clinic Pregnancy and Anxiety",
        topic="pregnancy_anxiety",
    ),
    RagSource(
        id="mayo_prenatal_depression",
        url="https://www.mayoclinic.org/healthy-lifestyle/pregnancy-week-by-week/expert-answers/antidepressants/faq-20058348",
        title="Mayo Clinic Prenatal Depression",
        topic="prenatal_depression",
    ),
    
    # ACOG (American College of Obstetricians and Gynecologists)
    RagSource(
        id="acog_anxiety_pregnancy",
        url="https://www.acog.org/womens-health/faqs/anxiety-and-pregnancy",
        title="ACOG Anxiety and Pregnancy",
        topic="pregnancy_anxiety",
    ),
    RagSource(
        id="acog_postpartum_depression",
        url="https://www.acog.org/womens-health/faqs/postpartum-depression",
        title="ACOG Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="acog_prenatal_care",
        url="https://www.acog.org/womens-health/faqs/prenatal-care",
        title="ACOG Prenatal Care",
        topic="prenatal_care",
    ),
    
    # March of Dimes
    RagSource(
        id="marchofdimes_pregnancy",
        url="https://www.marchofdimes.org/find-support/topics/pregnancy",
        title="March of Dimes Pregnancy",
        topic="pregnancy_overview",
    ),
    RagSource(
        id="marchofdimes_postpartum",
        url="https://www.marchofdimes.org/find-support/topics/postpartum",
        title="March of Dimes Postpartum",
        topic="postpartum_care",
    ),
    RagSource(
        id="marchofdimes_baby_health",
        url="https://www.marchofdimes.org/find-support/topics/baby",
        title="March of Dimes Baby Health",
        topic="infant_health",
    ),
    
    # Cleveland Clinic
    RagSource(
        id="cleveland_postpartum_depression",
        url="https://my.clevelandclinic.org/health/diseases/9312-postpartum-depression",
        title="Cleveland Clinic Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="cleveland_pregnancy_anxiety",
        url="https://my.clevelandclinic.org/health/diseases/22693-pregnancy-anxiety",
        title="Cleveland Clinic Pregnancy Anxiety",
        topic="pregnancy_anxiety",
    ),
    
    # WebMD
    RagSource(
        id="webmd_postpartum_depression",
        url="https://www.webmd.com/depression/postpartum-depression",
        title="WebMD Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="webmd_pregnancy_emotions",
        url="https://www.webmd.com/baby/guide/emotions-during-pregnancy",
        title="WebMD Emotions During Pregnancy",
        topic="pregnancy_emotions",
    ),
    
    # American Pregnancy Association
    RagSource(
        id="apa_depression_pregnancy",
        url="https://americanpregnancy.org/healthy-pregnancy/pregnancy-health-wellness/depression-during-pregnancy/",
        title="APA Depression During Pregnancy",
        topic="prenatal_depression",
    ),
    RagSource(
        id="apa_postpartum_depression",
        url="https://americanpregnancy.org/healthy-pregnancy/first-year-of-life/postpartum-depression/",
        title="APA Postpartum Depression",
        topic="postpartum_depression",
    ),
    RagSource(
        id="apa_newborn_care",
        url="https://americanpregnancy.org/healthy-pregnancy/first-year-of-life/caring-for-newborn/",
        title="APA Newborn Care",
        topic="newborn_care",
    ),
    
    # La Leche League (Breastfeeding)
    RagSource(
        id="lll_breastfeeding_basics",
        url="https://www.llli.org/breastfeeding-info/",
        title="La Leche League Breastfeeding Info",
        topic="breastfeeding",
    ),
    
    # Healthline
    RagSource(
        id="healthline_postpartum_anxiety",
        url="https://www.healthline.com/health/postpartum-anxiety",
        title="Healthline Postpartum Anxiety",
        topic="postpartum_anxiety",
    ),
    RagSource(
        id="healthline_pregnancy_stress",
        url="https://www.healthline.com/health/pregnancy/stress",
        title="Healthline Pregnancy Stress",
        topic="pregnancy_stress",
    ),
    
    # Tommy's (UK Pregnancy Charity)
    RagSource(
        id="tommys_mental_health",
        url="https://www.tommys.org/pregnancy-information/mental-health",
        title="Tommy's Mental Health in Pregnancy",
        topic="pregnancy_mental_health",
    ),
    RagSource(
        id="tommys_pregnancy_symptoms",
        url="https://www.tommys.org/pregnancy-information/pregnancy-symptoms",
        title="Tommy's Pregnancy Symptoms",
        topic="pregnancy_symptoms",
    ),
    
    # MGH Center for Women's Mental Health
    RagSource(
        id="mgh_perinatal_psychiatry",
        url="https://womensmentalhealth.org/specialty-clinics/perinatal-and-reproductive-psychiatry/",
        title="MGH Perinatal Psychiatry",
        topic="perinatal_mental_health",
    ),
    
    # Additional specialized sources
    RagSource(
        id="nimh_perinatal_depression",
        url="https://www.nimh.nih.gov/health/publications/perinatal-depression",
        title="NIMH Perinatal Depression",
        topic="perinatal_depression",
    ),
    RagSource(
        id="samhsa_maternal_mental_health",
        url="https://www.samhsa.gov/maternal-mental-health",
        title="SAMHSA Maternal Mental Health",
        topic="maternal_mental_health",
    ),
]


def load_extra_sources_from_file(filepath: Path = Path("backend/app/data/extra_sources.txt")) -> List[RagSource]:
    """
    Load additional sources from extra_sources.txt.
    
    Supports two formats:
    1. Pipe-delimited: id|url|language|category
       Example: custom_article|https://example.com/article|en|pregnancy_anxiety
    
    2. Plain URLs (for backward compatibility): https://example.com/article
    
    Lines starting with # are ignored (comments).
    """
    extra_sources = []
    
    if not filepath.exists():
        logger.info(f"[manifest] No extra_sources.txt found at {filepath}")
        return extra_sources
    
    try:
        with filepath.open("r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith("#"):
                    continue
                
                # Check if line is pipe-delimited or plain URL
                if "|" in line:
                    # Pipe-delimited format: id|url|language|category
                    parts = line.split("|")
                    if len(parts) < 2:
                        logger.warning(f"[manifest] Invalid line {line_num} in extra_sources.txt: {line}")
                        continue
                    
                    source_id = parts[0].strip()
                    url = parts[1].strip()
                    language = parts[2].strip() if len(parts) > 2 else "en"
                    category = parts[3].strip() if len(parts) > 3 else "general"
                    
                    if not source_id or not url:
                        logger.warning(f"[manifest] Empty id or url on line {line_num}")
                        continue
                else:
                    # Plain URL format (backward compatibility)
                    url = line
                    # Generate ID from URL
                    import hashlib
                    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()[:8]
                    source_id = f"extra_{url_hash}"
                    language = "en"
                    category = "general"
                
                extra_sources.append(RagSource(
                    id=source_id,
                    url=url,
                    title=source_id.replace("_", " ").title(),
                    topic=category,
                    language=language,
                    category=category,
                    origin="extra_url"
                ))
                
        logger.info(f"[manifest] Loaded {len(extra_sources)} extra sources from {filepath}")
        
    except Exception as e:
        logger.error(f"[manifest] Error loading extra_sources.txt: {e}")
    
    return extra_sources


def get_all_sources() -> List[RagSource]:
    """
    Return complete list of sources:
    - Static manifest (SOURCE_MANIFEST)
    - Extra URLs from extra_sources.txt
    """
    all_sources = list(SOURCE_MANIFEST)
    extra = load_extra_sources_from_file()
    all_sources.extend(extra)
    
    logger.info(f"[manifest] Total sources: {len(all_sources)} ({len(SOURCE_MANIFEST)} static + {len(extra)} extra)")
    return all_sources
