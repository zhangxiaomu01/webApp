uniform vec3 hair_tint = vec3(1.);
        uniform vec3 skin_tint = vec3(1.);
        uniform vec3 brow_tint = vec3(1.);
        varying vec3 tinted_rgb;
        void vertex() {
            // Each triangle carries one region code in the temporary A channel.
            float region = floor((1.-COLOR.a)*(65535./12000.) + .5);
            vec3 k = region == 1. ? skin_tint : region == 2. ? hair_tint : region == 4. ? brow_tint : vec3(1.);
            tinted_rgb = COLOR.rgb * k;
            if(region == 2. && hair_tint.x > 7.) {
                float y = dot(COLOR.rgb, vec3(.2126,.7152,.0722));
                tinted_rgb = mix(vec3(.105,.126,.160),vec3(.91,.913,.89), y/(y+.052));
            }
            COLOR.a = 1.;
        }
