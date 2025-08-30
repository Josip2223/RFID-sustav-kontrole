-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: rfid_projekt
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `evidencija`
--

DROP TABLE IF EXISTS `evidencija`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evidencija` (
  `id` int NOT NULL AUTO_INCREMENT,
  `korisnik` varchar(255) NOT NULL,
  `korisnik_uid` varchar(255) NOT NULL,
  `pozicija` varchar(255) NOT NULL,
  `pozicija_uid` varchar(255) NOT NULL,
  `vrijeme` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `is_latest` tinyint DEFAULT '0',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `evidencija`
--

LOCK TABLES `evidencija` WRITE;
/*!40000 ALTER TABLE `evidencija` DISABLE KEYS */;
INSERT INTO `evidencija` VALUES (1,'Josip Trohar','76FEED8C','Prijavljen','76FEED8C','2025-07-28 21:19:42',0),(2,'Josip Trohar','76FEED8C','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-07-28 21:19:49',0),(3,'Josipa Aračić','B4F8011E','Prijavljen','B4F8011E','2025-07-28 21:19:56',0),(4,'Josipa Aračić','B4F8011E','Provjera cirkulacionih pumpi','FA785F83','2025-07-28 21:20:07',0),(5,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-07-28 22:12:21',0),(6,'Josipa Aračić','B4F8011E','Prijavljen','B4F8011E','2025-08-01 06:36:01',0),(7,'Josip Trohar','76FEED8C','Prijavljen','76FEED8C','2025-08-01 06:36:46',0),(8,'Josip Trohar','76FEED8C','Provjera cirkulacionih pumpi','FA785F83','2025-08-01 06:37:05',0),(9,'Josip Trohar','76FEED8C','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-01 06:44:42',0),(10,'Josip Trohar','76FEED8C','Prijavljen','76FEED8C','2025-08-01 08:32:56',0),(11,'Josip Trohar','76FEED8C','Provjera cirkulacionih pumpi','FA785F83','2025-08-01 08:33:36',0),(12,'Josip Trohar','76FEED8C','Prijavljen','76FEED8C','2025-08-01 10:27:11',0),(13,'Josip Trohar','76FEED8C','Provjera cirkulacionih pumpi','FA785F83','2025-08-01 10:27:24',0),(14,'Josip Trohar','76FEED8C','Provjera ventilacije','3514ABA5','2025-08-01 10:28:57',0),(15,'Josipa Aračić','B4F8011E','Prijavljen','B4F8011E','2025-08-01 13:55:34',0),(16,'Josipa Aračić','B4F8011E','Prijavljen','B4F8011E','2025-08-26 17:56:02',1),(17,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-26 17:56:49',1),(18,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-26 19:19:56',1),(19,'Josipa Aračić','B4F8011E','Provjera cirkulacionih pumpi','FA785F83','2025-08-26 19:21:41',1),(20,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-26 19:24:51',1),(21,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-30 18:53:22',1),(22,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-30 18:55:55',1),(23,'Josipa Aračić','B4F8011E','Provjera pumpi i mješalica u prostoru pripreme boja','D0133583','2025-08-30 20:35:27',1),(24,'Josipa Aračić','B4F8011E','Provjera cirkulacionih pumpi','FA785F83','2025-08-30 20:39:59',1),(25,'Josipa Aračić','B4F8011E','Provjera cirkulacionih pumpi','FA785F83','2025-08-30 20:42:10',1);
/*!40000 ALTER TABLE `evidencija` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `korisnici`
--

DROP TABLE IF EXISTS `korisnici`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `korisnici` (
  `uid` varchar(255) NOT NULL,
  `ime` varchar(255) NOT NULL,
  PRIMARY KEY (`uid`),
  UNIQUE KEY `ime` (`ime`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `korisnici`
--

LOCK TABLES `korisnici` WRITE;
/*!40000 ALTER TABLE `korisnici` DISABLE KEYS */;
INSERT INTO `korisnici` VALUES ('76FEED8C','Josip Trohar'),('B4F8011E','Josipa Aračić');
/*!40000 ALTER TABLE `korisnici` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pozicije`
--

DROP TABLE IF EXISTS `pozicije`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pozicije` (
  `uid` varchar(255) NOT NULL,
  `opis` varchar(255) NOT NULL,
  PRIMARY KEY (`uid`),
  UNIQUE KEY `opis` (`opis`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pozicije`
--

LOCK TABLES `pozicije` WRITE;
/*!40000 ALTER TABLE `pozicije` DISABLE KEYS */;
INSERT INTO `pozicije` VALUES ('FA785F83','Provjera cirkulacionih pumpi'),('D0133583','Provjera pumpi i mješalica u prostoru pripreme boja'),('3514ABA5','Provjera ventilacije');
/*!40000 ALTER TABLE `pozicije` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-08-30 23:09:57
