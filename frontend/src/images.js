/**
 * Every picture on the website, in one place.  Files live in frontend/public/images/.
 * To use your own photo or artwork: copy the file into public/images/, then change `src` (and write a real `alt`) below.
 * For a photo of people, ALWAYS write an `alt` that describes it, and make sure everyone pictured gave written consent.
 * Slots with `enabled: false` stay hidden until you add a file and switch them on. See docs/IMAGES.md for sizes and tips.
 */
export const IMAGES = {
  hero:      { src: '/images/landing-sign-language-learning.webp', alt: 'A teenage boy using sign language while learning online from home.', width: 611, height: 407, enabled: true },
  learn:     { src: '/images/learn-workshop.webp', alt: 'A facilitator helps three learners work together around a laptop in a classroom.', width: 1152, height: 768, enabled: true },
  work:      { src: '/images/work-disability-support.jpg', alt: 'A wheelchair user working at a computer workstation with a headset.', width: 1920, height: 1276, enabled: true },
  grow:      { src: '/images/grow-small-business.jpg', alt: 'A woman planning work in a notebook beside her laptop.', width: 1920, height: 1272, enabled: true },
  employers: { src: '/images/employers.svg', alt: '', width: 640,  height: 400, enabled: true },   // employer band
  community: { src: '/images/community.jpg', alt: 'Describe your photo here', width: 1600, height: 700, enabled: false, caption: '' },   // wide photo band on the landing page
  welcome:   { src: '/images/welcome.jpg',   alt: 'Describe your photo here', width: 800,  height: 500, enabled: false },               // picture above the sign-in and sign-up forms
};
