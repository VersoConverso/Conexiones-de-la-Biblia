'use strict';
/* Pares conocidos para calibrar: citas del AT en el NT, paralelos y alusiones */
const CITAS = [
['Mateo 1:23','Isaías 7:14'],['Mateo 2:6','Miqueas 5:2'],['Mateo 2:15','Oseas 11:1'],['Mateo 2:18','Jeremías 31:15'],['Mateo 3:3','Isaías 40:3'],
['Mateo 4:4','Deuteronomio 8:3'],['Mateo 4:6','Salmos 91:11'],['Mateo 4:7','Deuteronomio 6:16'],['Mateo 4:10','Deuteronomio 6:13'],['Mateo 4:16','Isaías 9:2'],
['Mateo 8:17','Isaías 53:4'],['Mateo 9:13','Oseas 6:6'],['Mateo 11:10','Malaquías 3:1'],['Mateo 12:18','Isaías 42:1'],['Mateo 13:14','Isaías 6:9'],
['Mateo 13:35','Salmos 78:2'],['Mateo 15:8','Isaías 29:13'],['Mateo 19:5','Génesis 2:24'],['Mateo 21:5','Zacarías 9:9'],['Mateo 21:9','Salmos 118:26'],
['Mateo 21:13','Isaías 56:7'],['Mateo 21:16','Salmos 8:2'],['Mateo 21:42','Salmos 118:22'],['Mateo 22:32','Éxodo 3:6'],['Mateo 22:37','Deuteronomio 6:5'],
['Mateo 22:39','Levítico 19:18'],['Mateo 22:44','Salmos 110:1'],['Mateo 26:31','Zacarías 13:7'],['Mateo 27:46','Salmos 22:1'],['Marcos 12:29','Deuteronomio 6:4'],
['Lucas 4:18','Isaías 61:1'],['Juan 1:23','Isaías 40:3'],['Juan 2:17','Salmos 69:9'],['Juan 6:31','Salmos 78:24'],['Juan 12:15','Zacarías 9:9'],
['Juan 12:38','Isaías 53:1'],['Juan 19:24','Salmos 22:18'],['Juan 19:36','Éxodo 12:46'],['Juan 19:37','Zacarías 12:10'],['Hechos 2:17','Joel 2:28'],
['Hechos 2:25','Salmos 16:8'],['Hechos 2:34','Salmos 110:1'],['Hechos 4:11','Salmos 118:22'],['Hechos 4:25','Salmos 2:1'],['Hechos 8:32','Isaías 53:7'],
['Hechos 13:33','Salmos 2:7'],['Hechos 15:16','Amós 9:11'],['Romanos 1:17','Habacuc 2:4'],['Romanos 3:10','Salmos 14:1'],['Romanos 4:3','Génesis 15:6'],
['Romanos 9:13','Malaquías 1:2'],['Romanos 10:13','Joel 2:32'],['Romanos 10:15','Isaías 52:7'],['Romanos 12:19','Deuteronomio 32:35'],['Romanos 12:20','Proverbios 25:21'],
['1 Corintios 2:9','Isaías 64:4'],['1 Corintios 15:54','Isaías 25:8'],['1 Corintios 15:55','Oseas 13:14'],['2 Corintios 6:2','Isaías 49:8'],['Gálatas 3:11','Habacuc 2:4'],
['Gálatas 3:13','Deuteronomio 21:23'],['Efesios 4:26','Salmos 4:4'],['Efesios 6:2','Éxodo 20:12'],['Hebreos 1:5','Salmos 2:7'],['Hebreos 1:13','Salmos 110:1'],
['Hebreos 2:6','Salmos 8:4'],['Hebreos 3:7','Salmos 95:7'],['Hebreos 5:6','Salmos 110:4'],['Hebreos 8:8','Jeremías 31:31'],['Hebreos 10:5','Salmos 40:6'],
['Hebreos 12:5','Proverbios 3:11'],['Hebreos 13:5','Deuteronomio 31:6'],['Santiago 2:8','Levítico 19:18'],['Santiago 2:23','Génesis 15:6'],['Santiago 4:6','Proverbios 3:34'],
['1 Pedro 1:16','Levítico 11:44'],['1 Pedro 1:24','Isaías 40:6'],['1 Pedro 2:6','Isaías 28:16'],['1 Pedro 2:7','Salmos 118:22'],['1 Pedro 2:22','Isaías 53:9'],
['1 Pedro 3:10','Salmos 34:12'],['1 Pedro 5:5','Proverbios 3:34']];
const PARAL = [['Mateo 3:3','Marcos 1:3'],['Mateo 26:26','Marcos 14:22'],['Mateo 4:4','Lucas 4:4'],['Mateo 6:9','Lucas 11:2'],['Mateo 27:46','Marcos 15:34'],
['2 Samuel 22:2','Salmos 18:2'],['2 Reyes 18:13','Isaías 36:1'],['Salmos 14:1','Salmos 53:1'],['Salmos 70:1','Salmos 40:13'],['1 Crónicas 17:1','2 Samuel 7:1'],
['Esdras 2:1','Nehemías 7:6'],['Marcos 10:14','Lucas 18:16'],['Mateo 24:35','Lucas 21:33'],['1 Reyes 22:30','2 Crónicas 18:29'],['Salmos 108:1','Salmos 57:7']];
const ALUS = [['Apocalipsis 1:7','Daniel 7:13'],['Apocalipsis 1:7','Zacarías 12:10'],['Juan 1:29','Isaías 53:7'],['Mateo 26:64','Daniel 7:13'],['Juan 1:1','Génesis 1:1'],
['Romanos 16:20','Génesis 3:15'],['Gálatas 4:4','Génesis 3:15'],['Juan 3:14','Números 21:9'],['1 Corintios 5:7','Éxodo 12:21'],['Apocalipsis 21:1','Isaías 65:17'],['Apocalipsis 22:2','Génesis 2:9']];
module.exports = { CITAS, PARAL, ALUS };
