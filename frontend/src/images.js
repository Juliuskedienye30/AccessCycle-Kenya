/**
 * Every picture on the website, in one place.  Files live in frontend/public/images/.
 * To use your own photo or artwork: copy the file into public/images/, then change `src` (and write a real `alt`) below.
 * For a photo of people, ALWAYS write an `alt` that describes it, and make sure everyone pictured gave written consent.
 * Slots with `enabled: false` stay hidden until you add a file and switch them on. See docs/IMAGES.md for sizes and tips.
 */
export const IMAGES = {
  adapt:     { src: '/images/adapt.svg',     alt: '', width: 640,  height: 400, enabled: true },   // "Works the way you do" illustration
  learn:     { src: '/images/learn.svg',     alt: '', width: 640,  height: 400, enabled: true },   // Learn card
  work:      { src: '/images/work.svg',      alt: '', width: 640,  height: 400, enabled: true },   // Work card
  grow:      { src: '/images/grow.svg',      alt: '', width: 640,  height: 400, enabled: true },   // Grow card
  employers: { src: '/images/employers.svg', alt: '', width: 640,  height: 400, enabled: true },   // employer band
  community: { src: '/images/community.jpg', alt: 'Describe your photo here', width: 1600, height: 700, enabled: false, caption: '' },   // wide photo band on the landing page
  welcome:   { src: '/images/welcome.jpg',   alt: 'Describe your photo here', width: 800,  height: 500, enabled: false },               // picture above the sign-in and sign-up forms
};
