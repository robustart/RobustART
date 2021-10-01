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
    AutoAttackLi_8 = Column(Float)
    AutoAttackLi_2 = Column(Float)
    AutoAttackLi_0_5 = Column(Float)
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
    CWL2_8 = Column(Float)
    CWL2_2 = Column(Float)
    CWL2_0_5 = Column(Float)
    ImageNet_A_acu = Column(Float)
    ImageNet_A_rms = Column(Float)
    ImageNet_A_aupra = Column(Float)
    ImageNet_O_fpr95 = Column(Float)
    ImageNet_O_auroc = Column(Float)
    ImageNet_O_aupr = Column(Float)
    ImageNet_P_nmfp = Column(Float)
    ImageNet_C_mce = Column(Float)
    ImageNet_S_resize_pbi = Column(Float)
    ImageNet_S_resize_pna = Column(Float)
    ImageNet_S_resize_pbo = Column(Float)
    ImageNet_S_resize_pha = Column(Float)
    ImageNet_S_resize_pcu = Column(Float)
    ImageNet_S_resize_pla = Column(Float)
    ImageNet_S_resize_one = Column(Float)
    ImageNet_S_resize_obi = Column(Float)
    ImageNet_S_resize_oar = Column(Float)
    ImageNet_S_resize_ocu = Column(Float)
    ImageNet_S_resize_ola = Column(Float)
    ImageNet_S_decoder_p = Column(Float)
    ImageNet_S_decoder_o = Column(Float)
    ImageNet_S_decoder_f = Column(Float)
    ImageNet_S_nstd = Column(Float)

    def to_dict(self, keys=None):
        for key in keys:
            print(type(key))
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
    #print(json.dumps(list(data['leaderboard'])))

# from pyexcel_io.database.querysets import QuerysetsReader
# query_sets = mysession.query(Item).all()
# reader = QuerysetsReader(query_sets, data[0])
# results = reader.to_array()
# print(results)
# import json
# json.dumps(list(results))
