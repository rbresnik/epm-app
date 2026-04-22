<script setup>
import { ref } from "vue";
import { useLanguage } from "./composables/language";

const { language, isLanguageReady, hasLanguageSelection, setLanguage, t } = useLanguage();
const currentYear = new Date().getFullYear();
const isMobileMenuOpen = ref(false);

function toggleMobileMenu() {
  isMobileMenuOpen.value = !isMobileMenuOpen.value;
}

function closeMobileMenu() {
  isMobileMenuOpen.value = false;
}
</script>

<template>
  <div v-if="isLanguageReady" class="app-shell">
    <div v-if="!hasLanguageSelection" class="language-modal-overlay">
      <section class="language-modal" role="dialog" aria-modal="true" aria-labelledby="language-title">
        <h2 id="language-title">Select Your Language</h2>
        <p class="muted">Seleccione su idioma</p>
        <div class="actions language-actions">
          <button type="button" @click="setLanguage('en')">English</button>
          <button type="button" @click="setLanguage('es')">Spanish</button>
        </div>
      </section>
    </div>

    <header id="main-header" class="et_header_style_centered et_nav_text_color_light" data-height-onload="115">
      <div class="container clearfix ep-header-inner">
        <div class="logo_container ep-logo-row">
          <a href="https://elpueblomex.com/" class="ep-logo-link">
            <img src="https://elpueblomex.com/wp-content/uploads/2023/06/logo-final-el-pueblo-mex.png" width="3001" height="485" alt="El Pueblo Mexican Food" id="logo" data-height-percentage="91" />
          </a>
        </div>
        <div id="et-top-navigation" data-height="115" data-fixed-height="40" class="ep-nav-row">
          <nav id="top-menu-nav">
            <ul id="top-menu" class="nav">
              <li class="menu-item"><a href="https://elpueblomex.com/">{{ t("HOME", "INICIO") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/menu/">{{ t("MENU", "MENU") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/del-mar-bar/">{{ t("BARS", "BARES") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/order-online-selection/">{{ t("ORDER", "ORDENAR") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/gallery/">{{ t("GALLERY", "GALERIA") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/catering/">{{ t("CATERING", "CATERING") }}</a></li>
              <li class="menu-item"><a href="https://elpueblomex.com/latest-news/">{{ t("NEWS", "NOTICIAS") }}</a></li>
              <li class="menu-item current-menu-item">
                <a href="https://elpueblomex.com/job-openings/" aria-current="page">{{ t("CAREERS", "EMPLEOS") }}</a>
              </li>
              <li class="menu-item menu-item-has-children">
                <a href="https://elpueblomex.com/locations/">{{ t("LOCATIONS", "UBICACIONES") }}</a>
                <ul class="sub-menu">
                  <li class="menu-item">
                    <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-cardiff-by-the-sea/">Cardiff-By-The-Sea</a>
                  </li>
                  <li class="menu-item">
                    <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-carlsbad/">Carlsbad</a>
                  </li>
                  <li class="menu-item">
                    <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-carmel-valley/">Carmel Valley</a>
                  </li>
                  <li class="menu-item">
                    <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-del-mar/">Del Mar</a>
                  </li>
                </ul>
              </li>
              <li class="menu-item">
                <a href="https://elpueblomex.com/event-space-reservation/">{{ t("RESERVE", "RESERVAR") }}</a>
              </li>
              <li class="menu-item">
                <a href="https://elpueblomex.com/el-pueblo-mex-gives-back/">{{ t("GIVE BACK", "APOYA") }}</a>
              </li>
              <li class="menu-item">
                <a href="https://elpueblomex.com/contact-us/">{{ t("CONTACT", "CONTACTO") }}</a>
              </li>
            </ul>
          </nav>
          <div id="et_mobile_nav_menu">
            <div class="mobile_nav" :class="{ opened: isMobileMenuOpen, closed: !isMobileMenuOpen }">
              <button
                type="button"
                class="mobile_menu_bar mobile_menu_bar_toggle"
                :aria-expanded="isMobileMenuOpen ? 'true' : 'false'"
                aria-controls="site-mobile-menu"
                @click="toggleMobileMenu"
              ></button>
              <ul v-if="isMobileMenuOpen" id="site-mobile-menu" class="et_mobile_menu">
                <li class="menu-item"><a href="https://elpueblomex.com/" @click="closeMobileMenu">{{ t("HOME", "INICIO") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/menu/" @click="closeMobileMenu">{{ t("MENU", "MENU") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/del-mar-bar/" @click="closeMobileMenu">{{ t("BARS", "BARES") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/order-online-selection/" @click="closeMobileMenu">{{ t("ORDER", "ORDENAR") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/gallery/" @click="closeMobileMenu">{{ t("GALLERY", "GALERIA") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/catering/" @click="closeMobileMenu">{{ t("CATERING", "CATERING") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/latest-news/" @click="closeMobileMenu">{{ t("NEWS", "NOTICIAS") }}</a></li>
                <li class="menu-item current-menu-item">
                  <a href="https://elpueblomex.com/job-openings/" aria-current="page" @click="closeMobileMenu">{{ t("CAREERS", "EMPLEOS") }}</a>
                </li>
                <li class="menu-item mobile-menu-heading">{{ t("LOCATIONS", "UBICACIONES") }}</li>
                <li class="menu-item mobile-sub-item">
                  <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-cardiff-by-the-sea/" @click="closeMobileMenu">Cardiff-By-The-Sea</a>
                </li>
                <li class="menu-item mobile-sub-item">
                  <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-carlsbad/" @click="closeMobileMenu">Carlsbad</a>
                </li>
                <li class="menu-item mobile-sub-item">
                  <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-carmel-valley/" @click="closeMobileMenu">Carmel Valley</a>
                </li>
                <li class="menu-item mobile-sub-item">
                  <a href="https://elpueblomex.com/locations/el-pueblo-mexican-food-in-del-mar/" @click="closeMobileMenu">Del Mar</a>
                </li>
                <li class="menu-item"><a href="https://elpueblomex.com/event-space-reservation/" @click="closeMobileMenu">{{ t("RESERVE", "RESERVAR") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/el-pueblo-mex-gives-back/" @click="closeMobileMenu">{{ t("GIVE BACK", "APOYA") }}</a></li>
                <li class="menu-item"><a href="https://elpueblomex.com/contact-us/" @click="closeMobileMenu">{{ t("CONTACT", "CONTACTO") }}</a></li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </header>
    <div class="language-switch-row">
      <div class="language-switch" role="group" aria-label="Language selector">
        <button
          type="button"
          class="language-switch-btn"
          :class="{ active: language === 'en' }"
          :aria-pressed="language === 'en'"
          @click="setLanguage('en')"
        >
          English
        </button>
        <button
          type="button"
          class="language-switch-btn"
          :class="{ active: language === 'es' }"
          :aria-pressed="language === 'es'"
          @click="setLanguage('es')"
        >
          Spanish
        </button>
      </div>
    </div>
    <main class="site-content">
      <RouterView />
    </main>
    <footer class="ep-site-footer">
      <nav class="ep-site-footer-nav">
        <a href="https://elpueblomex.com/">Home</a>
        <a href="https://elpueblomex.com/menu">Menu</a>
        <a href="https://elpueblomex.com/contact">Contact</a>
        <a href="https://elpueblomex.com/privacy-policy">Privacy Policy</a>
        <a href="https://elpueblomex.com/californiaconsumerprivacy/">Do Not Sell or Share My Info</a>
        <a href="https://elpueblomex.com/accessibility-statement">Accessibility</a>
        <a href="https://elpueblomex.com/terms">Terms of Use</a>
      </nav>
      <p>&copy; {{ currentYear }} El Pueblo Mexican Food - All Rights Reserved</p>
      <a
        href="https://ep-empapp-hiringhub.web.app/admin/login"
        target="_blank"
        rel="noopener noreferrer"
        class="ep-site-footer-hiringhub"
      >
        {{ t("Hiring Hub", "Centro de Contratacion") }}
      </a>
    </footer>
  </div>
</template>

<style>
.ep-site-footer {
  background: #000;
  color: #ccc;
  padding: 40px 0;
  text-align: center;
  font-size: 14px;
}

.ep-site-footer-nav {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 18px;
  margin-bottom: 12px;
  padding: 0 16px;
}

.ep-site-footer a {
  color: #fff;
  text-decoration: none;
  transition: color 0.3s, text-shadow 0.3s;
}

.ep-site-footer a:hover {
  color: #ff0000 !important;
  text-shadow: 0 0 6px #ff0000;
}

.ep-site-footer p {
  margin-top: 12px;
  margin-bottom: 0;
  color: #999;
  letter-spacing: 0.3px;
}

.ep-site-footer-hiringhub {
  display: inline-block;
  margin-top: 12px;
}

@media (max-width: 600px) {
  .ep-site-footer-nav {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
