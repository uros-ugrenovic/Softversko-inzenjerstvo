-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 19, 2026 at 04:48 PM
-- Server version: 10.4.27-MariaDB
-- PHP Version: 8.2.0

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `freetrip`
--

-- --------------------------------------------------------

--
-- Table structure for table `korisnici`
--

CREATE TABLE `korisnici` (
  `id` int(11) NOT NULL,
  `ime` varchar(50) NOT NULL,
  `prezime` varchar(50) NOT NULL,
  `telefon` varchar(30) DEFAULT NULL,
  `email` varchar(100) NOT NULL,
  `lozinka` varchar(255) NOT NULL,
  `lokacija` varchar(100) DEFAULT '',
  `uloga` varchar(20) DEFAULT 'korisnik',
  `slika` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `korisnici`
--

INSERT INTO `korisnici` (`id`, `ime`, `prezime`, `telefon`, `email`, `lozinka`, `lokacija`, `uloga`, `slika`) VALUES
(13, 'Petar', 'Peric', '063123456', 'petar.peric@gmail.com', '1bb0330dde1460ec67ccd92d289a4b4f$3597b25ad12f76bc6cf8b17bfb8774d6111658e2102f1513647b84e640f5ae9e', '', 'korisnik', NULL),
(14, 'Miroslav', 'Antic', '064123456789', 'mika.antic@gmail.com', '3cd4a6eca310d5fdf2f63c5643b5f57e$77d73f5d53954851a5125a9869634dc393f1a40837f7be22e3f8a0ce4aef4549', '', 'korisnik', NULL),
(15, 'Admin', 'Admin', '123456789', 'admin@freetrip.com', 'dbcf7d0a3231ffee0e982688bccfb5df$a86c2c34e2b2adea110a52d88c6dddcd2fb0d02c9595adbcebd82de56c1a8ff4', '', 'admin', NULL),
(16, 'admin2', 'amdin2', '12345678', 'admin2@freetrip.com', 'ee1693ad534ee2dc0c5274a03f677a4c$cb6498bc98335743ff0c3529a8203710d40aef0350076163a8bb3c11d1bf4f4e', '', 'admin', NULL),
(17, 'admin3', 'Admin3', '123456789', 'admin3@freetrip.com', '94e7ecf2454a34a647bbbf07d9b4e349$cfa47af834640b46201d294213ac6f3ae30ac95ecb2f9bf78db150adc9fdb293', '', 'admin', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `oglasi`
--

CREATE TABLE `oglasi` (
  `id` int(11) NOT NULL,
  `korisnik_id` int(11) DEFAULT NULL,
  `tip` enum('smestaj','putovanje') NOT NULL,
  `naslov` varchar(150) NOT NULL,
  `adresa` varchar(200) DEFAULT NULL,
  `od_mesto` varchar(100) DEFAULT NULL,
  `do_mesto` varchar(100) DEFAULT NULL,
  `vreme_polaska` varchar(50) DEFAULT NULL,
  `marka_auta` varchar(100) DEFAULT NULL,
  `telefon` varchar(30) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `opis` text DEFAULT NULL,
  `datum_postavljanja` varchar(20) DEFAULT NULL,
  `slika` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `oglasi`
--

INSERT INTO `oglasi` (`id`, `korisnik_id`, `tip`, `naslov`, `adresa`, `od_mesto`, `do_mesto`, `vreme_polaska`, `marka_auta`, `telefon`, `email`, `opis`, `datum_postavljanja`, `slika`) VALUES
(16, 13, 'putovanje', 'Vozim do BG-a', NULL, 'Niš', 'Beograd', '14.12.2026 12:45', 'BMW 320d', '063123456', 'petar.peric@gmail.com', 'Polazak sa parkinga Delta Planet.', '19.12.2026.', NULL),
(17, 13, 'smestaj', 'Stan sa pogledom na glavnu ulicu', 'Vožda Karađorđa 35, Niš', NULL, NULL, NULL, NULL, '063123456', 'petar.peric@gmail.com', 'Stan za dve osobe', '19.12.2026.', NULL),
(18, 14, 'putovanje', 'Voznja BG-NS', NULL, 'Beograd', 'Novi Sad', '25.12.2026', 'Audi A4', '064123456789', 'mika.antic@gmail.com', 'Voznja', '19.12.2026.', NULL),
(19, 14, 'smestaj', 'Stan sa pogledom na Savu', 'Hercegovacka 14A, Beograd', NULL, NULL, NULL, NULL, '064123456789', 'mika.antic@gmail.com', 'Dajem stan za dve osoba na besplatno koriscenje.', '19.12.2026.', NULL);

-- --------------------------------------------------------

--
-- Table structure for table `omiljeno`
--

CREATE TABLE `omiljeno` (
  `id` int(11) NOT NULL,
  `korisnik_id` int(11) NOT NULL,
  `oglas_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `omiljeno`
--

INSERT INTO `omiljeno` (`id`, `korisnik_id`, `oglas_id`) VALUES
(18, 14, 17),
(19, 14, 16),
(20, 15, 16),
(21, 15, 17),
(22, 15, 18),
(23, 15, 19),
(24, 16, 19),
(25, 16, 18),
(26, 16, 17),
(27, 16, 16);

-- --------------------------------------------------------

--
-- Table structure for table `poruke`
--

CREATE TABLE `poruke` (
  `id` int(11) NOT NULL,
  `posiljalac_id` int(11) NOT NULL,
  `primalac_id` int(11) NOT NULL,
  `tekst` text NOT NULL,
  `vreme` datetime DEFAULT current_timestamp(),
  `procitano` tinyint(1) DEFAULT 0,
  `slika` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `poruke`
--

INSERT INTO `poruke` (`id`, `posiljalac_id`, `primalac_id`, `tekst`, `vreme`, `procitano`, `slika`) VALUES
(89, 14, 13, 'Pozdrav', '2026-12-19 13:03:43', 1, NULL),
(90, 13, 14, 'Pozdrav', '2026-12-19 13:04:15', 1, NULL),
(94, 15, 16, 'Pozdrav', '2026-12-19 14:48:49', 1, NULL),
(95, 16, 15, 'Pozdrav', '2026-12-19 14:49:18', 1, NULL),
(96, 13, 15, '[PRIJAVA PROBLEMA]: Imam problem pri prijavi', '2026-12-19 14:50:00', 1, NULL),
(97, 15, 13, 'Opisite problem', '2026-12-19 14:55:48', 1, NULL),
(98, 14, 16, '[PRIJAVA PROBLEMA]: imam problem', '2026-12-19 14:59:38', 1, NULL),
(99, 16, 14, 'Opisite problem', '2026-12-19 14:59:52', 0, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `prijave_problema`
--

CREATE TABLE `prijave_problema` (
  `id` int(11) NOT NULL,
  `korisnik_id` int(11) DEFAULT NULL,
  `opis` text NOT NULL,
  `datum` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `prijave_problema`
--

INSERT INTO `prijave_problema` (`id`, `korisnik_id`, `opis`, `datum`) VALUES
(4, 13, 'Imam problem pri prijavi', '2026-12-19 14:50:00'),
(5, 14, 'imam problem', '2026-12-19 14:59:38');

-- --------------------------------------------------------

--
-- Table structure for table `recenzije`
--

CREATE TABLE `recenzije` (
  `id` int(11) NOT NULL,
  `oglas_id` int(11) NOT NULL,
  `korisnik_id` int(11) NOT NULL,
  `ocena` int(11) NOT NULL,
  `komentar` text DEFAULT NULL,
  `datum` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `recenzije`
--

INSERT INTO `recenzije` (`id`, `oglas_id`, `korisnik_id`, `ocena`, `komentar`, `datum`) VALUES
(13, 17, 14, 4, '', '19.12.2026.'),
(15, 17, 14, 0, 'radi sve super', '19.12.2026.'),
(16, 16, 14, 2, '', '19.12.2026.'),
(17, 16, 14, 0, 'sve je bilo u redu udobna voznja, prijatan vozac', '19.12.2026.');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `korisnici`
--
ALTER TABLE `korisnici`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `oglasi`
--
ALTER TABLE `oglasi`
  ADD PRIMARY KEY (`id`),
  ADD KEY `korisnik_id` (`korisnik_id`);

--
-- Indexes for table `omiljeno`
--
ALTER TABLE `omiljeno`
  ADD PRIMARY KEY (`id`),
  ADD KEY `korisnik_id` (`korisnik_id`),
  ADD KEY `oglas_id` (`oglas_id`);

--
-- Indexes for table `poruke`
--
ALTER TABLE `poruke`
  ADD PRIMARY KEY (`id`),
  ADD KEY `posiljalac_id` (`posiljalac_id`),
  ADD KEY `primalac_id` (`primalac_id`);

--
-- Indexes for table `prijave_problema`
--
ALTER TABLE `prijave_problema`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `recenzije`
--
ALTER TABLE `recenzije`
  ADD PRIMARY KEY (`id`),
  ADD KEY `oglas_id` (`oglas_id`),
  ADD KEY `korisnik_id` (`korisnik_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `korisnici`
--
ALTER TABLE `korisnici`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT for table `oglasi`
--
ALTER TABLE `oglasi`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=20;

--
-- AUTO_INCREMENT for table `omiljeno`
--
ALTER TABLE `omiljeno`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=28;

--
-- AUTO_INCREMENT for table `poruke`
--
ALTER TABLE `poruke`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=100;

--
-- AUTO_INCREMENT for table `prijave_problema`
--
ALTER TABLE `prijave_problema`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `recenzije`
--
ALTER TABLE `recenzije`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `oglasi`
--
ALTER TABLE `oglasi`
  ADD CONSTRAINT `oglasi_ibfk_1` FOREIGN KEY (`korisnik_id`) REFERENCES `korisnici` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `omiljeno`
--
ALTER TABLE `omiljeno`
  ADD CONSTRAINT `omiljeno_ibfk_1` FOREIGN KEY (`korisnik_id`) REFERENCES `korisnici` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `omiljeno_ibfk_2` FOREIGN KEY (`oglas_id`) REFERENCES `oglasi` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `poruke`
--
ALTER TABLE `poruke`
  ADD CONSTRAINT `poruke_ibfk_1` FOREIGN KEY (`posiljalac_id`) REFERENCES `korisnici` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `poruke_ibfk_2` FOREIGN KEY (`primalac_id`) REFERENCES `korisnici` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `recenzije`
--
ALTER TABLE `recenzije`
  ADD CONSTRAINT `recenzije_ibfk_1` FOREIGN KEY (`oglas_id`) REFERENCES `oglasi` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `recenzije_ibfk_2` FOREIGN KEY (`korisnik_id`) REFERENCES `korisnici` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
