from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from ai.config import config


@dataclass
class Location:
    name: str
    lat: float
    lon: float
    category: str = ""
    description: str = ""

    def to_tuple(self) -> Tuple[float, float]:

        return (self.lat, self.lon)

    def to_dict(self) -> Dict[str, Any]:

        return {
            "name": self.name,
            "lat": self.lat,
            "lon": self.lon,
            "category": self.category,
            "description": self.description
        }





# Aliases

ALIASES: Dict[str, List[str]] = {

    # Landmarks


    "برج میلاد": [
        "میلاد",
        "برج میلاد تهران",
    ],

    "برج آزادی": [
        "آزادی",
    ],

    "پل طبیعت": [
        "پل اب و آتش",
        "پل آب و آتش",
    ],

    # Recreation

    "دریاچه خلیج فارس": [
        "چیتگر",
        "دریاچه چیتگر",
    ],

    "بام لند": [
        "باملند",
    ],

    "باغ گیاه شناسی ملی ایران": [
        "باغ گیاه شناسی",
    ],

    # Universities

    "دانشکده ملی مهارت شریعتی": [
        "دانشگاه شریعتی",
        "فنی حرفه ای شریعتی",
    ],

    "دانشگاه صنعتی شریف": [
        "دانشگاه شریف",
    ],

    "دانشگاه صنعتی امیرکبیر": [
        "دانشگاه امیرکبیر",
    ],

    "دانشگاه علم و صنعت ایران": [
        "دانشگاه علم و صنعت",
    ],

    # Hospitals

    "بیمارستان میلاد": [
        "میلاد بیمارستان",
    ],

    "بیمارستان امام خمینی": [
        "امام خمینی",
    ],

    # Shopping Centers

    "ایران مال": [
        "Iran Mall",
    ],

    "مرکز خرید کوروش": [
        "کوروش",
        "کوروش مال",
    ],

    "پالادیوم": [
        "مرکز خرید پالادیوم",
    ],

    "اپال": [
        "مرکز خرید اپال",
    ],

    "تیراژه": [
        "مرکز خرید تیراژه",
    ],

    "سام سنتر": [
        "Sam Center",
    ],

}

# Location Data
LOCATIONS_DATA: Dict[str, Tuple[float, float]] = {

    # Squares

    "میدان آزادی": (35.699722, 51.337778),
    "میدان انقلاب": (35.700600, 51.392200),
    "میدان ولیعصر": (35.711583, 51.407028),
    "میدان هفت تیر": (35.715944, 51.425833),
    "میدان ونک": (35.757800, 51.409500),
    "میدان رسالت": (35.735900, 51.475200),
    "میدان فردوسی": (35.696800, 51.414400),
    "میدان فاطمی": (35.721800, 51.398800),
    "میدان امام حسین": (35.689639, 51.447306),
    "میدان صنعت": (35.756400, 51.363500),
    "میدان پونک": (35.785000, 51.324900),
    "میدان تجریش": (35.804700, 51.428800),
    "میدان هروی": (35.773600, 51.479000),
    "میدان صادقیه": (35.720800, 51.331500),
    "میدان راه آهن": (35.652400, 51.385600),

    # Neighborhoods

    "تجریش": (35.804700, 51.428800),
    "نیاوران": (35.816400, 51.471000),
    "فرمانیه": (35.806600, 51.465400),
    "الهیه": (35.798800, 51.431400),
    "زعفرانیه": (35.812500, 51.409800),
    "ولنجک": (35.805900, 51.397400),
    "قیطریه": (35.795200, 51.445300),
    "دروس": (35.774800, 51.454200),
    "پاسداران": (35.777200, 51.466700),
    "اختیاریه": (35.789200, 51.465100),
    "سیدخندان": (35.740500, 51.442800),
    "یوسف آباد": (35.733400, 51.394800),
    "امیرآباد": (35.729600, 51.388700),
    "گیشا": (35.729900, 51.364400),
    "شهرک غرب": (35.759000, 51.375000),
    "سعادت آباد": (35.789100, 51.381200),
    "مرزداران": (35.744300, 51.351400),
    "جنت آباد": (35.763400, 51.307600),
    "اکباتان": (35.707300, 51.309900),
    "دهکده المپیک": (35.754500, 51.302800),
    "تهرانپارس": (35.736800, 51.538500),
    "نارمک": (35.733000, 51.531800),
    "حکیمیه": (35.749400, 51.567200),
    "تهرانسر": (35.689400, 51.260200),
    "شهرری": (35.601700, 51.438800),
    "نازی آباد": (35.646400, 51.399800),
    "خانی آباد": (35.637700, 51.389500),
    "عبدل آباد": (35.618500, 51.371500),
    "جوادیه": (35.655800, 51.377500),
    "منیریه": (35.682300, 51.399900),
    "بهجت آباد": (35.715200, 51.411400),
    "مجیدیه": (35.744600, 51.463700),
    "شمیران نو": (35.789400, 51.496500),
    "اقدسیه": (35.811900, 51.484700),
    "دولت": (35.773500, 51.436400),
    "مینی سیتی": (35.818300, 51.504800),

    # Landmarks & Tourist Attractions

    "برج میلاد": (35.744720, 51.375280),
    "برج آزادی": (35.699722, 51.337778),
    "پل طبیعت": (35.754400, 51.415700),
    "بام تهران": (35.821800, 51.417700),
    "توچال": (35.885300, 51.422100),

    "کاخ سعدآباد": (35.817900, 51.425800),
    "کاخ نیاوران": (35.815800, 51.473300),
    "کاخ گلستان": (35.679400, 51.420800),
    "کاخ صاحبقرانیه": (35.815700, 51.472800),

    "باغ کتاب تهران": (35.751500, 51.429300),
    "باغ موزه دفاع مقدس": (35.755900, 51.428000),
    "کتابخانه ملی": (35.767200, 51.437300),

    "برج طغرل": (35.601400, 51.439400),
    "برج بین الملل": (35.790700, 51.401700),

    # Lakes & Recreation

    "دریاچه خلیج فارس": (35.746800, 51.216000),
    "بام لند": (35.744500, 51.218800),
    "آبشار تهران": (35.773300, 51.236800),
    "باغ گیاه شناسی ملی ایران": (35.742200, 51.183300),

    # Parks & Green Spaces

    "پارک ملت": (35.770300, 51.408800),
    "پارک لاله": (35.712700, 51.392800),
    "پارک آب و آتش": (35.754300, 51.414800),
    "پارک جمشیدیه": (35.821800, 51.474500),
    "پارک ساعی": (35.741600, 51.409200),
    "پارک گفتگو": (35.732400, 51.347600),
    "پارک نهج البلاغه": (35.764800, 51.342500),
    "پارک پردیسان": (35.748800, 51.356600),
    "پارک قیطریه": (35.795600, 51.445500),
    "پارک چیتگر": (35.734600, 51.188700),
    "پارک لویزان": (35.779700, 51.500700),
    "پارک پلیس": (35.748800, 51.506200),
    "پارک سرخه حصار": (35.726700, 51.565300),
    "پارک ولایت": (35.624500, 51.379300),
    "پارک هنرمندان": (35.709700, 51.423700),
    "پارک ارم": (35.724700, 51.274600),
    "باغ ایرانی": (35.763600, 51.446500),
    "باغ پرندگان تهران": (35.770900, 51.509200),
    "بوستان یاس": (35.768800, 51.458200),
    "بوستان نوروز": (35.753400, 51.419200),
    "بوستان جوانمردان": (35.753000, 51.328000),

    # Shopping Centers

    "ایران مال": (35.755203, 51.192392),
    "مرکز خرید کوروش": (35.727700, 51.313600),
    "پالادیوم": (35.804800, 51.423200),
    "اپال": (35.788600, 51.369700),
    "تیراژه": (35.770000, 51.317500),
    "تیراژه ۲": (35.756500, 51.329000),
    "سام سنتر": (35.790200, 51.420700),
    "ارگ تجریش": (35.806000, 51.430000),
    "اطلس مال": (35.807000, 51.474000),
    "رزمال": (35.769800, 51.234000),
    "گالریا": (35.807400, 51.409200),
    "مگامال": (35.704700, 51.303400),
    "میلاد نور": (35.758700, 51.379000),
    "سانا سنتر": (35.794800, 51.419000),
    "روشا": (35.799000, 51.414800),
    "قائم تجریش": (35.806200, 51.430800),
    "هایپراستار": (35.725000, 51.311000),

    # Universities

    "دانشگاه تهران": (35.703800, 51.395100),
    "دانشگاه صنعتی شریف": (35.703300, 51.351600),
    "دانشگاه صنعتی امیرکبیر": (35.703900, 51.410800),
    "دانشگاه علم و صنعت ایران": (35.733000, 51.506500),
    "دانشگاه شهید بهشتی": (35.804800, 51.397600),
    "دانشگاه علامه طباطبایی": (35.739200, 51.388500),
    "دانشگاه تربیت مدرس": (35.728800, 51.394800),
    "دانشگاه خواجه نصیر": (35.740200, 51.434800),
    "دانشگاه الزهرا": (35.781700, 51.388000),
    "دانشگاه خوارزمی تهران": (35.704600, 51.397400),
    "دانشگاه آزاد تهران مرکز": (35.724000, 51.427000),
    "دانشگاه آزاد علوم تحقیقات": (35.769500, 51.330000),
    "دانشگاه شاهد": (35.627500, 51.379500),
    "دانشکده ملی مهارت شریعتی": (35.620809, 51.398057),

    # Hospitals

    "بیمارستان میلاد": (35.739700, 51.374400),
    "بیمارستان امام خمینی": (35.705300, 51.391300),
    "بیمارستان شریعتی": (35.746500, 51.396400),
    "بیمارستان رسول اکرم": (35.704100, 51.358300),
    "بیمارستان عرفان": (35.769600, 51.370800),
    "بیمارستان عرفان نیایش": (35.758000, 51.350500),
    "بیمارستان آتیه": (35.762500, 51.381500),
    "بیمارستان خاتم الانبیا": (35.767500, 51.404500),
    "بیمارستان سینا": (35.687800, 51.416700),
    "بیمارستان لقمان": (35.681000, 51.399000),
    "بیمارستان طالقانی": (35.787800, 51.407000),
    "بیمارستان شهدای تجریش": (35.803800, 51.431000),
    "بیمارستان مفید": (35.803000, 51.454000),
    "بیمارستان مسیح دانشوری": (35.807700, 51.473800),

    # Transportation

    "فرودگاه مهرآباد": (35.689200, 51.313400),
    "فرودگاه امام خمینی": (35.416100, 51.152200),
    "راه آهن تهران": (35.652400, 51.385600),
    "ترمینال جنوب": (35.635800, 51.423100),
    "ترمینال غرب": (35.707700, 51.315300),
    "ترمینال شرق": (35.739300, 51.540600),
    "ترمینال بیهقی": (35.735500, 51.415500),

    # Stadiums

    "ورزشگاه آزادی": (35.723900, 51.274900),
    "ورزشگاه تختی": (35.682800, 51.483200),
    "ورزشگاه شیرودی": (35.717000, 51.427000),
    "ورزشگاه پاس قوامین": (35.770800, 51.331500),

    # Metro Stations

    "مترو آزادی": (35.699600, 51.337500),
    "مترو صادقیه": (35.720700, 51.331000),
    "مترو تجریش": (35.805000, 51.428900),
    "مترو امام خمینی": (35.689500, 51.414200),
    "مترو تئاتر شهر": (35.700700, 51.409500),
    "مترو ولیعصر": (35.714000, 51.407000),
    "مترو هفت تیر": (35.731800, 51.426000),
    "مترو میدان انقلاب": (35.700600, 51.392500),
    "مترو دانشگاه تهران": (35.703200, 51.395000),

    # Important Places

    "بازار بزرگ تهران": (35.676700, 51.421800),
    "مجتمع کامپیوتر پایتخت": (35.741700, 51.424000),
    "بازار موبایل ایران": (35.692000, 51.420000),
    "مرکز خرید علاالدین": (35.692500, 51.416800),
    "خیابان ولیعصر": (35.715000, 51.410000),
    "خیابان انقلاب": (35.700000, 51.392000),
    "نمایشگاه بین المللی تهران": (35.775000, 51.405000),
    "مصلی تهران": (35.744000, 51.421500),
    "برج سفید": (35.793000, 51.442000),
    "برج آسمان": (35.789500, 51.430500),
    "برج سامان": (35.795000, 51.430000),
}

class LocationManager:

    def __init__(self) -> None:

        self._config = config.search


        self._locations = LOCATIONS_DATA


        self._cache: Dict[str, List[str]] = {}


        self._location_objects: Dict[str, Location] = {}


        self._alias_index: Dict[str, str] = {}


        for name, (lat, lon) in self._locations.items():
            self._location_objects[name] = Location(
                name=name,
                lat=lat,
                lon=lon
            )



        for main_name, aliases in ALIASES.items():


            normalized_main = self._normalize_text(main_name)

            self._alias_index[normalized_main] = main_name


            for alias in aliases:
                normalized_alias = self._normalize_text(alias)

                self._alias_index[normalized_alias] = main_name


    def _normalize_text(self, text: str) -> str:

        text = text.replace("‌", "")


        text = " ".join(text.split())

        return text.strip()

    def _resolve_name(self, name: str) -> str:


        normalized = self._normalize_text(name)

        return self._alias_index.get(
            normalized,
            name
        )

    def search(self, query: str) -> List[str]:

        query = self._normalize_text(query)

        if len(query) < self._config.MIN_QUERY_LENGTH:
            return []

        cache_key = query

        if cache_key in self._cache:
            return self._cache[cache_key]

        normalized_query = query.replace(" ", "")

        results = set()


        for name in self._locations.keys():

            normalized_name = (
                self._normalize_text(name)
                .replace(" ", "")
            )

            if normalized_query in normalized_name:
                results.add(name)


        for alias, main_name in self._alias_index.items():

            normalized_alias = (
                alias.replace(" ", "")
            )

            if normalized_query in normalized_alias:
                results.add(main_name)




        def relevance_score(name):

            normalized_name = (
                self._normalize_text(name)
                .replace(" ", "")
            )

            return (
                normalized_name != normalized_query,
                not normalized_name.startswith(
                    normalized_query
                ),
                len(normalized_name)
            )


        matches = sorted(
            results,
            key=relevance_score
        )


        matches = matches[
            :self._config.MAX_RESULTS
        ]


        if self._config.CACHE_SEARCH:
            self._cache[cache_key] = matches


        return matches

    def get_coordinates(self, name: str) -> Optional[Tuple[float, float]]:

        resolved_name = self._resolve_name(name)

        return self._locations.get(resolved_name)

    def get_location(self, name: str) -> Optional[Location]:

        resolved_name = self._resolve_name(name)

        return self._location_objects.get(
            resolved_name
        )

    def get_all_locations(self) -> List[str]:

        return list(self._locations.keys())

    def get_all_with_coordinates(self) -> Dict[str, Tuple[float, float]]:

        return self._locations.copy()

    def get_location_count(self) -> int:

        return len(self._locations)

    def clear_cache(self) -> None:

        self._cache.clear()

    def get_statistics(self) -> Dict[str, Any]:



        return {
            "total_locations": len(self._locations),
            "total_aliases": len(self._alias_index),
            "cache_size": len(self._cache),
            "config_max_results": self._config.MAX_RESULTS
        }

    def __repr__(self) -> str:
        """String representation of location manager."""
        return f"LocationManager(locations={len(self._locations)}, cache={len(self._cache)})"



LOCATIONS = LOCATIONS_DATA

# Manager instance
location_manager = LocationManager()



def search_locations(query: str) -> List[str]:

    return location_manager.search(query)


def get_coordinates(name: str) -> Optional[Tuple[float, float]]:

    return location_manager.get_coordinates(name)


def get_all_locations() -> List[str]:

    return location_manager.get_all_locations()


def get_all_with_coordinates() -> Dict[str, Tuple[float, float]]:

    return location_manager.get_all_with_coordinates()




def get_module_info() -> Dict[str, Any]:

    return {
        "name": "locations",
        "version": "1.0",
        "description": "Tehran location data and search",
        "total_locations": len(LOCATIONS_DATA),
        "manager": str(location_manager)
    }