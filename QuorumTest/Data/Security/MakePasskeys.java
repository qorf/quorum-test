import java.io.ByteArrayOutputStream;
import java.math.BigInteger;
import java.security.*;
import java.security.interfaces.*;
import java.security.spec.*;
import java.util.*;

/*
    Writes the made.* and rsa.* values in passkeys.txt, which the Passkey tests
    read. The private keys are made here, used, and thrown away, so a new answer
    can't be added for the old keys. To add one, add a line to main, run this,
    and replace all of the made.* and rsa.* lines with what it prints:

        java MakePasskeys.java

    The one.* and synced.* values came from Chrome's pretend device instead, and
    aren't made here.

    Most of these answers are wrong in one way but signed correctly. If only the
    signature were checked, they would be accepted, so each one tests a single
    check in Libraries.Security.Passkey.
*/
public class MakePasskeys {
    static final String ADDRESS = "https://www.example.com";

    // The flags, which are explained in the plugin, Passkey.java.
    static final int HERE = 0x01, CHECKED = 0x04, CAN_SYNC = 0x08, SYNCED = 0x10, NEW_KEY = 0x40, EXTRAS = 0x80;
    static final int GOOD = HERE | CHECKED;
    static final byte[] NO_EXTRAS = {(byte) 0xa0};

    static PrivateKey key;
    static String method;

    public static void main(String[] args) throws Exception {
        byte[] site = sha256("www.example.com".getBytes());
        byte[] identifier = new byte[16];
        for (int i = 0; i < 16; i++) {
            identifier[i] = (byte) (i + 1);
        }
        KeyPairGenerator curve = KeyPairGenerator.getInstance("EC");
        curve.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair pair = curve.generateKeyPair();
        byte[] publicKey = writeES256((ECPublicKey) pair.getPublic());
        key = pair.getPrivate();
        method = "SHA256withECDSA";

        print("made.identifier", identifier);
        System.out.println("made.key=ES256:" + base64(pair.getPublic().getEncoded()));
        System.out.println("made.otherkey=ES256:" + base64(curve.generateKeyPair().getPublic().getEncoded()));

        // Sign-ins. The tests load this passkey with a counter of 5.
        byte[] browser = browser("get", 9, ADDRESS, "false}");
        byte[] device = device(site, GOOD, 6);
        sign("made.good", browser, device);
        sign("made.moreentries", browser("get", 9, ADDRESS, "false,\"other\":\"entry\"}"), device);
        sign("made.extras", browser, join(device(site, GOOD | EXTRAS, 6), NO_EXTRAS));
        sign("made.create", browser("create", 9, ADDRESS, "false}"), device);
        sign("made.challenge", browser("get", 8, ADDRESS, "false}"), device);
        sign("made.address", browser("get", 9, "https://shop.example.com", "false}"), device);
        sign("made.frame", browser("get", 9, ADDRESS, "true}"), device);
        sign("made.longer", browser("get", 9, ADDRESS, "falsehood}"), device);
        sign("made.unfinished", browser("get", 9, ADDRESS, "false"), device);
        sign("made.site", browser, device(sha256("www.example.org".getBytes()), GOOD, 6));
        sign("made.nothere", browser, device(site, CHECKED, 6));
        sign("made.notchecked", browser, device(site, HERE, 6));
        sign("made.cansync", browser, device(site, GOOD | CAN_SYNC, 6));
        sign("made.oddsync", browser, device(site, GOOD | SYNCED, 6));
        sign("made.size", browser, join(device, new byte[1]));
        sign("made.short", browser, Arrays.copyOf(device, 36));
        sign("made.same", browser, device(site, GOOD, 5));
        sign("made.lower", browser, device(site, GOOD, 4));
        sign("made.zero", browser, device(site, GOOD, 0));
        sign("made.huge", browser, device(site, GOOD, 0x80000000));

        // New passkeys. These aren't signed.
        print("made.new.browser", browser("create", 7, ADDRESS, "false}"));
        print("made.new.good", newKey(site, 0, identifier, publicKey));
        print("made.new.extras", join(newKey(site, EXTRAS, identifier, publicKey), NO_EXTRAS));
        print("made.new.longest", newKey(site, 0, new byte[1023], publicKey));
        print("made.new.toolong", newKey(site, 0, new byte[1024], publicKey));
        print("made.new.noidentifier", newKey(site, 0, new byte[0], publicKey));
        print("made.new.nokey", device(site, GOOD, 1));
        // The key is there, but the flag that says so isn't.
        byte[] unflagged = newKey(site, 0, identifier, publicKey);
        unflagged[32] = (byte) GOOD;
        print("made.new.unflagged", unflagged);
        // The flag is there, but the rest stops early.
        print("made.new.unfinished", Arrays.copyOf(newKey(site, 0, identifier, publicKey), 40));
        // The identifier says it is longer than everything that was sent.
        byte[] overlong = newKey(site, 0, identifier, publicKey);
        overlong[53] = 2;
        print("made.new.overlong", overlong);
        byte[] ed25519 = {(byte) 0xa4, 1, 1, 3, 0x27, 0x20, 6, 0x21, 0x58, 0x20};
        print("made.new.ed25519", newKey(site, 0, identifier, join(ed25519, new byte[32])));

        KeyPairGenerator rsa = KeyPairGenerator.getInstance("RSA");
        rsa.initialize(1024);
        print("made.new.rsa1024", newKey(site, 0, identifier, writeRS256((RSAPublicKey) rsa.generateKeyPair().getPublic())));

        // The kind some Windows computers use.
        rsa.initialize(2048);
        pair = rsa.generateKeyPair();
        key = pair.getPrivate();
        method = "SHA256withRSA";
        System.out.println("rsa.key=RS256:" + base64(pair.getPublic().getEncoded()));
        print("rsa.new.good", newKey(site, 0, identifier, writeRS256((RSAPublicKey) pair.getPublic())));
        byte[] rsaKey = writeRS256((RSAPublicKey) pair.getPublic());
        print("rsa.new.extrabyte", newKey(site, 0, identifier, join(rsaKey, new byte[1])));
        // The modulus is bytes 11 to 266. It must use its highest bit, and be odd.
        byte[] small = rsaKey.clone();
        small[11] &= 0x7f;
        print("rsa.new.small", newKey(site, 0, identifier, small));
        byte[] even = rsaKey.clone();
        even[266] &= ~1;
        print("rsa.new.even", newKey(site, 0, identifier, even));
        sign("rsa.good", browser, device);
        sign("rsa.frame", browser("get", 9, ADDRESS, "true}"), device);
    }

    /* What a browser writes. A challenge is 32 bytes that are all the same number. */
    static byte[] browser(String type, int challenge, String address, String ending) {
        byte[] bytes = new byte[32];
        Arrays.fill(bytes, (byte) challenge);
        return ("{\"type\":\"webauthn." + type + "\",\"challenge\":\"" + base64(bytes)
            + "\",\"origin\":\"" + address + "\",\"crossOrigin\":" + ending).getBytes();
    }

    static byte[] device(byte[] site, int flags, int counter) throws Exception {
        return join(site, new byte[] {(byte) flags}, number(counter, 4));
    }

    static byte[] newKey(byte[] site, int flags, byte[] identifier, byte[] publicKey) throws Exception {
        return join(device(site, GOOD | NEW_KEY | flags, 1), new byte[16], number(identifier.length, 2), identifier, publicKey);
    }

    static byte[] writeES256(ECPublicKey key) throws Exception {
        byte[] start = {(byte) 0xa5, 1, 2, 3, 0x26, 0x20, 1, 0x21, 0x58, 0x20};
        byte[] middle = {0x22, 0x58, 0x20};
        return join(start, unsigned(key.getW().getAffineX(), 32), middle, unsigned(key.getW().getAffineY(), 32));
    }

    static byte[] writeRS256(RSAPublicKey key) throws Exception {
        int size = key.getModulus().bitLength() / 8;
        byte[] start = {(byte) 0xa4, 1, 3, 3, 0x39, 1, 0, 0x20, 0x59};
        return join(start, number(size, 2), unsigned(key.getModulus(), size), new byte[] {0x21, 0x43, 1, 0, 1});
    }

    static void sign(String name, byte[] browser, byte[] device) throws Exception {
        Signature signature = Signature.getInstance(method);
        signature.initSign(key);
        signature.update(device);
        signature.update(sha256(browser));
        print(name + ".browser", browser);
        print(name + ".device", device);
        print(name + ".signature", signature.sign());
    }

    static byte[] number(int value, int size) {
        byte[] bytes = new byte[size];
        for (int i = 0; i < size; i++) {
            bytes[i] = (byte) (value >>> (8 * (size - 1 - i)));
        }
        return bytes;
    }

    /* A large number in exactly this many bytes, without Java's extra sign byte. */
    static byte[] unsigned(BigInteger value, int size) {
        byte[] from = value.toByteArray();
        byte[] to = new byte[size];
        for (int i = 0; i < size && i < from.length; i++) {
            to[size - 1 - i] = from[from.length - 1 - i];
        }
        return to;
    }

    static byte[] join(byte[]... parts) throws Exception {
        ByteArrayOutputStream all = new ByteArrayOutputStream();
        for (byte[] part : parts) {
            all.write(part);
        }
        return all.toByteArray();
    }

    static byte[] sha256(byte[] value) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(value);
    }

    static String base64(byte[] value) {
        return Base64.getUrlEncoder().withoutPadding().encodeToString(value);
    }

    static void print(String name, byte[] value) {
        System.out.println(name + "=" + base64(value));
    }
}
