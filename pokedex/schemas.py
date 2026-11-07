from pydantic import BaseModel, ConfigDict, Field


class SchemaAPI(BaseModel):
    model_config = ConfigDict(extra='ignore', populate_by_name=True)


class NamedRef(SchemaAPI):
    name: str
    url: str

    @property
    def id(self) -> int:
        return int(self.url.rstrip('/').rsplit('/', 1)[-1])


class Nom(SchemaAPI):
    name: str
    language: NamedRef


class TexteDescriptif(SchemaAPI):
    flavor_text: str
    language: NamedRef


def traduire(noms: list[Nom], defaut: str, langue: str = 'fr') -> str:
    for nom in noms:
        if nom.language.name == langue:
            return nom.name
    return defaut


class RelationsDegats(SchemaAPI):
    double_damage_to: list[NamedRef]
    half_damage_to: list[NamedRef]
    no_damage_to: list[NamedRef]


class TypeAPI(SchemaAPI):
    id: int
    name: str
    names: list[Nom]
    damage_relations: RelationsDegats


class TalentAPI(SchemaAPI):
    id: int
    name: str
    names: list[Nom]
    flavor_text_entries: list[TexteDescriptif] = []

    def description(self, langue: str = 'fr') -> str:
        textes = [t.flavor_text for t in self.flavor_text_entries if t.language.name == langue]
        if not textes and langue != 'en':
            return self.description('en')
        return ' '.join(textes[-1].split()) if textes else ''


class AttaqueAPI(SchemaAPI):
    id: int
    name: str
    names: list[Nom]
    type: NamedRef
    damage_class: NamedRef
    power: int | None
    accuracy: int | None
    pp: int | None


class EmplacementType(SchemaAPI):
    slot: int
    type: NamedRef


class StatAPI(SchemaAPI):
    base_stat: int = Field(ge=1)
    stat: NamedRef


class EmplacementTalent(SchemaAPI):
    ability: NamedRef
    is_hidden: bool


class AttaqueApprise(SchemaAPI):
    move: NamedRef


class Artwork(SchemaAPI):
    front_default: str | None = None


class AutresSprites(SchemaAPI):
    official_artwork: Artwork = Field(default_factory=Artwork, alias='official-artwork')


class Sprites(SchemaAPI):
    front_default: str | None = None
    other: AutresSprites = Field(default_factory=AutresSprites)

    @property
    def meilleur(self) -> str:
        return self.other.official_artwork.front_default or self.front_default or ''


class PokemonAPI(SchemaAPI):
    id: int
    name: str
    height: int
    weight: int
    types: list[EmplacementType] = Field(min_length=1, max_length=2)
    stats: list[StatAPI] = Field(min_length=6, max_length=6)
    abilities: list[EmplacementTalent]
    moves: list[AttaqueApprise]
    sprites: Sprites

    def stat(self, nom: str) -> int:
        return next(s.base_stat for s in self.stats if s.stat.name == nom)


class EspeceAPI(SchemaAPI):
    id: int
    name: str
    names: list[Nom]
