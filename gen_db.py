from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column , Integer, String, Float, Date

from pyexcel_xlsx import get_data
from pyexcel_io.database.common import SQLTableImporter, SQLTableImportAdapter, SQLTableExporter, SQLTableExportAdapter
from pyexcel_io.constants import DB_SQL
from pyexcel_io import save_data, get_data

engine = create_engine("sqlite:///sqlalchemy.db")
Base = declarative_base()
Session = sessionmaker(bind=engine)

class Item(Base):
    __tablename__='leaderboard'
    # 'Family', 'Architecture', 'Weight', 'Params(M)', 'Conv Params(M)', 'Flops(G)', 'Clean Acc', 'FGSM-(1-ASR)-8/255', 'FGSM-(1-ASR)-2/255', 'FGSM-(1-ASR)-0.5/255', 'PGD-Linf-8/255', 'PGD-Linf-2/255', 'PGD-Linf-0.5/255'
    id = Column(Integer, primary_key=True)
    Family = Column(String)
    Architecture = Column(String)
    Weight = Column(String)
    Params = Column(Float)
    Conv_Params = Column(Float)
    Flops = Column(Float)
    Clean_Acc = Column(Float)
    FGSM_8 = Column(Float)
    FGSM_2 = Column(Float)
    FGSM_0_5 = Column(Float)
    PGDLi_8 = Column(Float)
    PGDLi_2 = Column(Float)
    PGDLi_0_5 = Column(Float)
    AutoAccackLi_8 = Column(Float)
    AutoAccackLi_2 = Column(Float)
    AutoAccackLi_0_5 = Column(Float)
    MIMLi_8 = Column(Float)
    MIMLi_2 = Column(Float)
    MIMLi_0_5 = Column(Float)
    PGDL2_8 = Column(Float)
    PGDL2_2 = Column(Float)
    PGDL2_0_5 = Column(Float)
    DDNL2_8 = Column(Float)
    DDNL2_2 = Column(Float)
    DDNL2_0_5 = Column(Float)
    PGDL1_8 = Column(Float)
    PGDL1_2 = Column(Float)
    PGDL1_0_5 = Column(Float)
    def to_dict(self, keys=None):
        if keys:
            return { key: getattr(self, key) for key in keys }
        else:
            return {
                'name': self.name,
                'age': self.age,
                'address': self.address,
                'phone': self.phone,
                'email': self.email
            }


if __name__ == '__main__':

    Base.metadata.create_all(engine)

    data = get_data("data.xlsx")
    data = data['leaderboard']
    mysession = Session()
    importer = SQLTableImporter(mysession)
    adapter = SQLTableImportAdapter(Item)
    adapter.column_names = data[0]
    importer.append(adapter)
    save_data(importer, {adapter.get_name(): data[1:]}, file_type=DB_SQL)


    exporter = SQLTableExporter(mysession)
    adapter = SQLTableExportAdapter(Item)
    exporter.append(adapter)
    data = get_data(exporter, file_type=DB_SQL)
    import json
    print(json.dumps(list(data['leaderboard'])))

# from pyexcel_io.database.querysets import QuerysetsReader
# query_sets = mysession.query(Item).all()
# reader = QuerysetsReader(query_sets, data[0])
# results = reader.to_array()
# print(results)
# import json
# json.dumps(list(results))
