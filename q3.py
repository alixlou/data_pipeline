
import re
import os
import pandas as pd
from tqdm import tqdm
from q2 import download_audio, cut_audio
from typing import List
from q1 import convert_ids, contains_label

def filter_df(csv_path: str, label: str) ->  pd.DataFrame:
    """
    Écrivez une fonction qui prend le path vers le csv traité (dans la partie notebook de q1) et renvoie un df avec seulement les rangées qui contiennent l'étiquette `label`.

    Par exemple:
    get_ids("audio_segments_clean.csv", "Speech") ne doit renvoyer que les lignes où l'un des libellés est "Speech"
    """
    df = pd.read_csv(csv_path)
    df['label_names'] = df[' positive_labels'].apply(convert_ids)

    filtered_series = contains_label(df['label_names'], label)

    return df.loc[filtered_series.index]



def data_pipeline(csv_path: str, label: str) -> None:
    """
    En utilisant vos fonctions précédemment créées, écrivez une fonction qui prend un csv traité et pour chaque vidéo avec l'étiquette donnée:
    1. Le télécharge à <label>_raw/<ID>.mp3
    2. Le coupe au segment approprié
    3. L'enregistre dans <label>_cut/<ID>.mp3
    (n'oubliez pas de créer le dossier audio/ et le dossier label associé !).

    Il est recommandé d'itérer sur les rangées de filter_df().
    Utilisez tqdm pour suivre la progression du processus de téléchargement (https://tqdm.github.io/)

    Malheureusement, il est possible que certaines vidéos ne peuvent pas être téléchargées. Dans de tels cas, votre pipeline doit gérer l'échec en passant à la vidéo suivante avec l'étiquette.
    """
    # 1. Filtrer le df
    filtered_df = filter_df(csv_path, label)
    print(filtered_df)

    # Création des dossiers raw et cut
    raw_dir = f"{label}_raw"
    cut_dir = f"{label}_cut"
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(cut_dir, exist_ok=True)



    for index, row in tqdm(filtered_df.iterrows(), desc=f"Téléchargement {label}"):
        try:
            id = row['# YTID']
            start = row[' start_seconds']
            end = row[' end_seconds']
            
            raw_path = os.path.join(raw_dir, f"{id}.mp3")
            cut_path = os.path.join(cut_dir, f"{id}.mp3")
            
            download_audio(id, raw_path)
            cut_audio(raw_path, cut_path, start, end)
            
        except Exception as e:
            tqdm.write(f"Index {index} échoué: {e}")
            continue

    return





def rename_files(path_cut: str, csv_path: str) -> None:
    """
    Supposons que nous voulons maintenant renommer les fichiers que nous avons téléchargés dans `path_cut` pour inclure les heures de début et de fin ainsi que la longueur du segment. Alors que
    cela aurait pu être fait dans la fonction data_pipeline(), supposons que nous avons oublié et que nous ne voulons pas tout télécharger à nouveau.

    Écrivez une fonction qui, en utilisant regex (c'est-à-dire la bibliothèque `re`), renomme les fichiers existants de "<ID>.mp3" -> "<ID>_<start_seconds_int>_<end_seconds_int>_<length_int>.mp3"
    dans path_cut. csv_path est le chemin vers le csv traité à partir de q1. `path_cut` est un chemin vers le dossier avec l'audio coupé.

    Par exemple
    "--BfvyPmVMo.mp3" -> "--BfvyPmVMo_20_30_10.mp3"

    ## ATTENTION : supposez que l'YTID peut contenir des caractères spéciaux tels que '.' ou même '.mp3' ##
    """
    df = pd.read_csv(csv_path)

    for filename in os.listdir(path_cut):
        # On extrait l'ancien nom du fichier avec le .mp3
        id = re.match(r'^(.+)\.mp3$', filename)
        # Si le fichier n'est pas .mp3, on l'ignore
        if not id:
            continue

        ytid = id.group(1)    # le id peut contenir des caractères spéciaux

        # On trouve la ligne correspondante dans le csv
        matching_rows = df[df['# YTID'] == ytid]
            
        # Prendre la première occurence (au cas ou le meme id apparait 2 fois dans le csv)
        row = matching_rows.iloc[0]
        start = int(row[' start_seconds'])
        end = int(row[' end_seconds'])
        duration = end - start
        
        # Construction du nouveau nom de fichier et des chemisn
        new_filename = f"{ytid}_{start}_{end}_{duration}.mp3"
        old_path = os.path.join(path_cut, filename)
        new_path = os.path.join(path_cut, new_filename)
        
        # On renomme le fichier
        try:
            os.rename(old_path, new_path)
        except Exception as e:
            print(f"Erreur dans {filename}: {e}")
    
    return


if __name__ == "__main__":
    print(filter_df("audio_segments_clean.csv", "Laughter"))
    data_pipeline("audio_segments_clean.csv", "Laughter")
    rename_files("Laughter_cut", "audio_segments_clean.csv")